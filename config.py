"""Runtime settings for the EIDO prototype."""

from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parent
MODES = frozenset({"production", "demo"})
DEFAULT_RELEVANCE_THRESHOLD = 0.35
