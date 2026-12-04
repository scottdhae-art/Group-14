"""Bounded Python requests to a local Ollama process."""

import json
import math
import re
from collections.abc import Sequence
from time import perf_counter
from urllib.parse import urlsplit


class LocalModelError(RuntimeError):
    """An optional local operation failed and may be replaced by retrieval."""


def loopback_url(host):
    try:
        url = urlsplit(host)
        port = url.port
    except (TypeError, ValueError) as exc:
        raise LocalModelError("invalid_host") from exc
    if (
        url.scheme != "http"
        or url.hostname not in {"127.0.0.1", "::1", "localhost"}
        or url.username is not None or url.password is not None
        or url.path not in {"", "/"} or url.query or url.fragment
        or host.strip() != host or any(c in host for c in "\\\r\n\t")
        or port == 0
    ):
        raise LocalModelError("invalid_host")
    address = "[::1]" if url.hostname == "::1" else "127.0.0.1"
    return f"http://{address}:{port or 11434}"


def _remove_authorization(request):
    # The SDK can inherit OLLAMA_API_KEY. EIDO sends no authorization to its loopback server.
    request.headers.pop("authorization", None)


def embedding_vectors(rows, count):
    if not isinstance(rows, Sequence) or isinstance(rows, (str, bytes)) or len(rows) != count:
        raise LocalModelError("invalid_embedding_count")
    vectors = []
    for row in rows:
        if (not isinstance(row, Sequence) or not 1 <= len(row) <= 8192
                or any(type(x) not in {int, float} or not math.isfinite(x) for x in row)
                or not math.isfinite(norm := math.hypot(*row)) or not norm
                or (vectors and len(row) != len(vectors[0]))):
            raise LocalModelError("invalid_embedding")
        vectors.append(tuple(x / norm for x in row))
    return tuple(vectors)


class OllamaClient:
    def __init__(self, settings, *, transport=None):
        self.settings = settings
        self.host = loopback_url(settings.host)
        self._sdk = transport
        self._models = None
        self._checked = set()
        self.timings = []

    def __enter__(self):
        return self

    def __exit__(self, *_):
        if self._sdk is not None:
            self._sdk.close()

    def _request(self, operation, **kwargs):
        import_failures = (ImportError, TypeError, ValueError, ConnectionError, OSError)
        start = perf_counter()
        try:
            from httpx import HTTPError, TimeoutException
            from ollama import Client, ResponseError

            try:
                if self._sdk is None:
                    self._sdk = Client(
                        host=self.host, timeout=self.settings.timeout, trust_env=False, follow_redirects=False,
                        event_hooks={"request": [_remove_authorization]},
                    )
                response = getattr(self._sdk, operation)(**kwargs)
            except TimeoutException as exc:
                raise LocalModelError("timeout") from exc
            except ResponseError as exc:
                reason = "model_unavailable" if exc.status_code == 404 else "model_error"
                raise LocalModelError(reason) from exc
            except HTTPError as exc:
                raise LocalModelError("connection_error") from exc
        except import_failures as exc:
            raise LocalModelError("client_unavailable_or_invalid_response") from exc
        timings = {"operation": operation, "wall_ms": round((perf_counter() - start) * 1000, 3)}
        for key in ("load_duration", "eval_duration", "total_duration"):
            value = getattr(response, key, None)
            if type(value) is int and value >= 0:
                timings[key + "_ms"] = round(value / 1_000_000, 3)
        self.timings.append(timings)
        return response

    def model_digest(self, model):
        if (not isinstance(model, str) or not re.fullmatch(r"[a-zA-Z0-9._/-]+:[a-zA-Z0-9._-]+", model)
                or "cloud" in model.casefold()):
            raise LocalModelError("nonlocal_or_invalid_model")
        if self._models is None:
            listing = self._request("list")
            self._models = {
                item.model: item.digest for item in listing.models
                if item.model and item.digest and item.size
            }
        if model not in self._models:
            raise LocalModelError("model_unavailable")
        if model not in self._checked:
            details = self._request("show", model=model)
            metadata = details.model_dump() if hasattr(details, "model_dump") else {}
            info = details.modelinfo or {}
            if (
                any(metadata.get(key) or getattr(details, key, None) for key in ("remote_host", "remote_model"))
                or any(("remote" in key.casefold() or "cloud" in key.casefold()) and value for key, value in info.items())
                or not details.details or details.details.format != "gguf" or not info.get("general.architecture")
            ):
                raise LocalModelError("local_weights_unverified")
            self._checked.add(model)
        return self._models[model]

    def embed(self, texts):
        model = self.settings.embedding_model
        self.model_digest(model)
        response = self._request(
            "embed", model=model, input=list(texts), truncate=False, keep_alive="3m",
            options={"num_ctx": 2048},
        )
        if response.model != model:
            raise LocalModelError("unexpected_embedding_model")
        return embedding_vectors(response.embeddings, len(texts))

    def generate(self, messages, schema):
        model = self.settings.generation_model
        self.model_digest(model)
        response = self._request(
            "chat", model=model, messages=messages, format=schema, think=False, stream=False,
            options={"temperature": 0, "seed": 42, "num_ctx": 2048, "num_predict": 384}, keep_alive="5m",
        )
        if (response.model != model or response.done is not True or response.done_reason not in {None, "stop"}
                or not isinstance(response.message.content, str) or len(response.message.content) > 6_000
                or response.message.tool_calls):
            raise LocalModelError("invalid_generation")
        try:
            return json.loads(response.message.content)
        except ValueError as exc:
            raise LocalModelError("invalid_generation_json") from exc
