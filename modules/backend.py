"""Local, retrieval-only question answering for the Streamlit provider screens."""

from pymupdf import FileDataError

from config import DEFAULT_RELEVANCE_THRESHOLD, MODES, PROJECT_ROOT
from modules.document_loader import load_approved_documents, split_into_passages
from modules.response_handler import ACCOUNT_REQUEST, Response, build_response, refusal
from modules.retrieval import VALID_PROVIDERS
from modules.vector_retrieval import ProviderIndex


MAX_QUESTION_LENGTH = 1200
DEMO_SOURCE_TYPES = frozenset({"fictional_test", "fictional_demo"})


class EidoBackend:
    """An index for one approved corpus mode, reusable across questions."""

    def __init__(self, passages, *, mode="production", threshold=DEFAULT_RELEVANCE_THRESHOLD, top_k=3):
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
            elif mode == "production" and source_type == "official_public_document" and status == "approved":
                eligible.append(passage)

        self._mode = mode
        self._threshold = threshold
        self._top_k = top_k
        self._index = ProviderIndex(eligible)
        self._providers = {passage["provider"].strip().upper() for passage in eligible}

    @classmethod
    def from_registry(
        cls,
        *,
        mode="production",
        threshold=DEFAULT_RELEVANCE_THRESHOLD,
        top_k=3,
        registry_path=PROJECT_ROOT / "data/document_registry.json",
        base_folder=PROJECT_ROOT / "data/knowledge_base",
    ):
        documents = load_approved_documents(registry_path, base_folder, test_mode=mode == "demo")
        return cls(split_into_passages(documents), mode=mode, threshold=threshold, top_k=top_k)

    def answer(self, question, provider) -> Response:
        if not isinstance(question, str) or not question.strip() or len(question) > MAX_QUESTION_LENGTH:
            return refusal("invalid_question", self._mode)
        if not isinstance(provider, str) or provider.strip().upper() not in VALID_PROVIDERS:
            return refusal("invalid_provider", self._mode)
        provider = provider.strip().upper()
        question = " ".join(question.split())
        if ACCOUNT_REQUEST.search(question):
            return refusal("account_specific", self._mode)
        if provider not in self._providers:
            return refusal("empty_knowledge_base", self._mode)

        matches = self._index.retrieve(question, provider, top_k=self._top_k)
        return build_response(question, matches, self._mode, self._threshold)


def answer_question(question, provider, *, mode="production") -> Response:
    """Answer using the current registry, with a safe response on data errors."""
    if mode not in MODES:
        raise ValueError("Mode must be production or demo.")
    try:
        backend = EidoBackend.from_registry(mode=mode)
    except (OSError, ValueError, FileDataError):
        return refusal("knowledge_base_unavailable", mode)
    return backend.answer(question, provider)
