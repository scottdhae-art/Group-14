"""Shared lexical retrieval and optional local AI for public utility questions."""

from pymupdf import FileDataError

from config import AISettings, DEFAULT_RELEVANCE_THRESHOLD, GENERAL_SCOPE, MODES, PRODUCTION_CORPUS, PRODUCTION_REGISTRY, PROJECT_ROOT
from modules.document_loader import load_approved_documents, split_into_passages
from modules.local_rag import LocalRag
from modules.production_corpus import load_production_passages
from modules.production_evidence import answer_from_index, normalize_lookup, question_parts
from modules.response_handler import Response, build_response, is_account_request, refusal
from modules.retrieval import VALID_PROVIDERS, retrieve_by_provider
from modules.support_routing import (
    evidence_referrals, general_topic, infer_provider, named_providers, strip_provider_names, support_referrals, triage,
)
from modules.vector_retrieval import ProviderIndex


MAX_QUESTION_LENGTH = 1200
DEMO_SOURCE_TYPES = frozenset({"fictional_test", "fictional_demo"})


class EidoBackend:
    """An index for one approved corpus mode, reusable across questions."""

    def __init__(
        self, passages, *, mode="production", threshold=DEFAULT_RELEVANCE_THRESHOLD,
        top_k=3, failed_providers=(), keyword=False, ai_settings=None, fallback_keyword=False,
    ):
        if mode not in MODES:
            raise ValueError("Mode must be production or demo.")
        if type(threshold) not in (int, float) or not 0 <= threshold <= 1:
            raise ValueError("Threshold must be between 0 and 1.")
        if type(top_k) is not int or top_k < 1:
            raise ValueError("top_k must be a positive integer.")

        eligible = []
        for passage in passages:
            source_type = passage.get("source_type")
            status = passage.get("approval_status")
            if mode == "demo" and source_type in DEMO_SOURCE_TYPES and status == "test_only":
                eligible.append(passage)
            elif (
                mode == "production" and source_type == "official_public_document" and status == "approved"
                and passage.get("review_status", "reviewed") == "reviewed"
            ):
                eligible.append(passage)

        self._mode = mode
        self._threshold = threshold
        self._top_k = top_k
        self._scopes = VALID_PROVIDERS | {GENERAL_SCOPE} if mode == "production" else VALID_PROVIDERS
        self._index = None if keyword else ProviderIndex(
            eligible, additional_scopes=self._scopes - VALID_PROVIDERS,
            normalizer=normalize_lookup if mode == "production" else None,
        )
        self._keyword_passages = eligible if mode == "demo" and (keyword or fallback_keyword) else ()
        self._fallback_keyword = mode == "demo" and fallback_keyword
        self._providers = {passage["provider"].strip().upper() for passage in eligible}
        self._failed_providers = frozenset(failed_providers)
        self._rag = None
        if not keyword and ai_settings and (ai_settings.generation or ai_settings.semantic):
            self._rag = LocalRag(eligible, self._index, ai_settings, threshold, corpus=mode)

    @classmethod
    def from_registry(
        cls,
        *,
        mode="production",
        threshold=DEFAULT_RELEVANCE_THRESHOLD,
        top_k=3,
        registry_path=None,
        base_folder=None,
        keyword=False,
        ai_settings=None,
        fallback_keyword=False,
    ):
        if mode not in MODES:
            raise ValueError("Mode must be production or demo.")
        if mode == "demo":
            registry = registry_path if registry_path is not None else PROJECT_ROOT / "data/document_registry.json"
            folder = base_folder if base_folder is not None else PROJECT_ROOT / "data/knowledge_base"
            documents = load_approved_documents(registry, folder, test_mode=True)
            passages = split_into_passages(documents)
            try:
                return cls(passages, mode=mode, threshold=threshold, top_k=top_k, keyword=keyword,
                           ai_settings=ai_settings, fallback_keyword=fallback_keyword)
            except (RuntimeError, ValueError):
                if keyword or not fallback_keyword:
                    raise
                return cls(passages, mode=mode, threshold=threshold, top_k=top_k, keyword=True)
        if keyword:
            raise ValueError("The partial keyword fallback is available in demo mode.")

        passages, failed = load_production_passages(
            registry_path if registry_path is not None else PRODUCTION_REGISTRY,
            base_folder if base_folder is not None else PRODUCTION_CORPUS,
        )
        return cls(passages, mode=mode, threshold=threshold, top_k=top_k, failed_providers=failed, ai_settings=ai_settings)

    def answer(self, question, provider) -> Response:
        if not isinstance(question, str) or not question.strip() or len(question) > MAX_QUESTION_LENGTH:
            return refusal("invalid_question", self._mode)
        if not isinstance(provider, str) or provider.strip().upper() not in self._scopes:
            return refusal("invalid_provider", self._mode)
        provider = provider.strip().upper()
        question = " ".join(question.split())
        if is_account_request(question, self._mode):
            return refusal("account_specific", self._mode)
        if provider not in self._providers:
            reason = "knowledge_base_unavailable" if provider in self._failed_providers else "empty_knowledge_base"
            return refusal(reason, self._mode)
        if self._mode == "production":
            response = answer_from_index(question, provider, self._index, self._threshold, self._top_k)
        elif self._index is None:
            return self._keyword_answer(question, provider)
        else:
            try:
                matches = self._index.retrieve(question, provider, top_k=self._top_k)
            except (RuntimeError, ValueError):
                if not self._fallback_keyword:
                    raise
                return self._keyword_answer(question, provider)
            response = build_response(question, matches, self._mode, self._threshold)

        response["engine"] = "tfidf"
        return self._rag.answer(question, provider, response) if self._rag else response

    def _keyword_answer(self, question, provider):
        matches = retrieve_by_provider(question, self._keyword_passages, provider, top_k=self._top_k)
        response = build_response(question, matches, self._mode, self._threshold)
        response["answer"] = "Keyword fallback · partial demonstration\n\n" + response["answer"]
        response["engine"] = "keyword"
        return response


def answer_question(question, provider, *, mode="production") -> Response:
    """Deterministic policy lookup for bill analysis and other internal callers."""
    return _answer_utility_question(question, provider, mode, lambda: EidoBackend.from_registry(mode=mode))


def answer_utility_question(question, provider=None, *, mode="production", keyword=False, fallback_keyword=False) -> Response:
    """Handle safety first, then query the selected provider or explicitly named providers."""
    settings = AISettings.from_environment()

    def load_backend():
        if mode == "demo" and (keyword or settings.mode == "keyword"):
            return EidoBackend.from_registry(mode=mode, keyword=True)
        if settings.generation or settings.semantic:
            return EidoBackend.from_registry(mode=mode, ai_settings=settings, fallback_keyword=mode == "demo")
        if mode == "demo" and fallback_keyword:
            return EidoBackend.from_registry(mode=mode, fallback_keyword=True)
        return EidoBackend.from_registry(mode=mode)

    return _answer_utility_question(question, provider, mode, load_backend)


def _answer_utility_question(question, provider, mode, load_backend) -> Response:
    if mode not in MODES:
        raise ValueError("Mode must be production or demo.")
    if not isinstance(question, str) or not question.strip() or len(question) > MAX_QUESTION_LENGTH:
        return refusal("invalid_question", mode)
    if provider is not None and (not isinstance(provider, str) or provider.strip().upper() not in VALID_PROVIDERS):
        return refusal("invalid_provider", mode)
    question = " ".join(question.split())
    provider = provider.strip().upper() if provider else None
    if escalation := triage(question, provider):
        reason, answer, references = escalation
        return Response(answer=answer, found=False, reason=reason, sources=[], mode=mode, referrals=references)
    named = named_providers(question)
    if provider and named and set(named) != {provider}:
        return Response(
            answer="Use Home to ask about more than one provider, or open the provider named in the question.",
            found=False, reason="provider_scope", sources=[], mode=mode, referrals=support_referrals(named),
        )
    parts = question_parts(question) if mode == "production" else (question,)
    if any(is_account_request(part, mode) for part in parts):
        response = refusal("account_specific", mode)
        response["referrals"] = support_referrals((provider,) if provider else named or infer_provider(question))
        return response
    backend = None

    def get_backend():
        nonlocal backend
        if backend is None:
            backend = load_backend()
        return backend

    answers = [_answer_part(part, provider, mode, get_backend) for part in parts]
    if len(answers) == 1:
        return answers[0]

    all_answered = all(result["found"] for result in answers)
    sources = {source["passage_id"]: source for result in answers for source in result["sources"]}
    referrals = {referral["url"]: referral for result in answers for referral in result.get("referrals", ())}
    response = Response(
        answer="\n\n".join(f"Part {index}\n{result['answer']}" for index, result in enumerate(answers, 1)),
        found=all_answered, reason=None if all_answered else "partial_question_evidence" if sources else answers[0]["reason"],
        sources=list(sources.values()), mode=mode, referrals=list(referrals.values()),
    )
    _merge_engine(response, answers)
    return response


def _merge_engine(response, answers):
    engines = {result["engine"] for result in answers if result.get("engine")}
    if engines:
        response["engine"] = next(iter(engines)) if len(engines) == 1 else "mixed"


def _answer_part(question, provider, mode, get_backend):
    named = named_providers(question)
    providers = (provider,) if provider else named
    if not providers:
        providers = (GENERAL_SCOPE,) if mode == "production" and general_topic(question) else infer_provider(question)
    if not providers:
        return Response(
            answer="Name JPS, NWC, Flow or Digicel in your question so EIDO can look for the right approved information.",
            found=False, reason="select_provider", sources=[], mode=mode, referrals=evidence_referrals(question, ()),
        )
    try:
        backend = get_backend()
        retrieval_question = strip_provider_names(question, preserve_products=mode == "production") if named else question
        answers = [backend.answer(retrieval_question or question, scope) for scope in providers]
    except (OSError, ValueError, RuntimeError, FileDataError):
        response = refusal("knowledge_base_unavailable", mode)
        response["referrals"] = support_referrals(providers)
        return response
    if len(answers) == 1:
        response = answers[0]
    else:
        response = Response(
            answer="\n\n".join(f"{scope}\n{result['answer']}" for scope, result in zip(providers, answers, strict=True)),
            found=all(result["found"] for result in answers),
            reason=None if all(result["found"] for result in answers) else "partial_provider_evidence",
            sources=[source for result in answers for source in result["sources"]], mode=mode,
        )
        _merge_engine(response, answers)
    if not response["found"]:
        response["referrals"] = evidence_referrals(question, providers)
    return response
