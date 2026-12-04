"""Runtime settings for the EIDO prototype."""

from dataclasses import dataclass
import math
import os
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parent
MODES = frozenset({"production", "demo"})
DEFAULT_RELEVANCE_THRESHOLD = 0.35
PRODUCTION_REGISTRY = PROJECT_ROOT / "data/production_document_registry.json"
PRODUCTION_CORPUS = PROJECT_ROOT / "data/production_knowledge_base"
GENERAL_SCOPE = "GENERAL"
MAX_BILL_UPLOAD_MB = 10
MAX_BILL_PDF_PAGES = 25
MAX_BILL_TEXT_LENGTH = 120_000
MAX_HISTORICAL_BILLS = 24
MIN_HISTOGRAM_OBSERVATIONS = 5
MAX_COMPARABLE_PERIOD_DAY_DIFFERENCE = 3


@dataclass(frozen=True)
class AISettings:
    """Runtime choices independent of the demo or production corpus."""

    mode: str = "tfidf"
    host: str = "http://127.0.0.1:11434"
    generation_model: str = "qwen3:4b"
    embedding_model: str = "qwen3-embedding:0.6b"
    timeout: float = 30.0
    semantic_threshold: float = 0.60
    semantic: bool = False
    generation: bool = False

    @classmethod
    def from_environment(cls):
        mode = os.getenv("EIDO_AI_MODE", "tfidf").strip().lower()
        if mode not in {"keyword", "tfidf", "qwen", "hybrid"}:
            return cls()

        def enabled(name, default):
            value = os.getenv(name)
            return default if value is None else value.strip().lower() in {"1", "true", "yes", "on"}

        try:
            timeout = float(os.getenv("EIDO_MODEL_TIMEOUT", "30"))
            threshold = float(os.getenv("EIDO_SEMANTIC_THRESHOLD", "0.60"))
            if not math.isfinite(timeout) or not 1 <= timeout <= 120 or not 0 < threshold <= 1:
                return cls()
        except ValueError:
            return cls()
        return cls(
            mode=mode, host=os.getenv("EIDO_OLLAMA_HOST", "http://127.0.0.1:11434"),
            generation_model=os.getenv("EIDO_GENERATION_MODEL", "qwen3:4b"),
            embedding_model=os.getenv("EIDO_EMBEDDING_MODEL", "qwen3-embedding:0.6b"),
            timeout=timeout, semantic_threshold=threshold,
            semantic=mode == "hybrid" and enabled("EIDO_ENABLE_SEMANTIC_RETRIEVAL", True),
            generation=mode in {"qwen", "hybrid"} and enabled("EIDO_ENABLE_GENERATION", True),
        )
