"""Explainable TF-IDF vectors with a shared document and query tokenizer."""

import math
import re
from collections import Counter

from modules.retrieval import preprocess_text


STOP_WORDS = frozenset(
    "a about an and are as at be been being but by can could did do does doing for "
    "from had has have how i if in is it me my of on or our please should so than "
    "that the their them then there these they this to was we were what when where "
    "which who will with would you your".split()
)

PHRASE_ALIASES = {
    "cannot get online": "connectivity problem",
    "can t get online": "connectivity problem",
    "get online": "connectivity",
    "not working": "problem",
    "stops working": "problem",
    "poor reception": "signal",
    "a c": "air conditioning",
}
PHRASE_PATTERN = re.compile(r"\b(?:" + "|".join(map(re.escape, PHRASE_ALIASES)) + r")\b")

TERM_ALIASES = {
    "accessing": "connectivity",
    "checking": "check",
    "conditioner": "conditioning",
    "conservation": "reduce",
    "conserve": "reduce",
    "consumption": "usage",
    "difficulties": "problem",
    "difficulty": "problem",
    "less": "reduce",
    "lower": "reduce",
    "phone": "mobile",
    "power": "electricity",
    "prevent": "reduce",
    "problems": "problem",
    "reducing": "reduce",
    "running": "usage",
    "save": "reduce",
    "troubleshoot": "problem",
    "troubleshooting": "problem",
    "use": "usage",
    "using": "usage",
    "waste": "unnecessary",
    "wasted": "unnecessary",
}


def content_terms(text):
    """Tokenize, normalize a small utility vocabulary, and remove stop words."""
    normalized = " ".join(preprocess_text(text))
    normalized = PHRASE_PATTERN.sub(lambda match: PHRASE_ALIASES[match[0]], normalized)
    return tuple(
        TERM_ALIASES.get(token, token)
        for token in normalized.split()
        if token not in STOP_WORDS
    )


class TfidfVectorizer:
    """Fit once on a corpus and transform texts in sorted vocabulary order."""

    def __init__(self, texts):
        document_frequency = Counter()
        document_count = 0
        for text in texts:
            document_frequency.update(set(content_terms(text)))
            document_count += 1

        self.vocabulary = tuple(sorted(document_frequency))
        self.inverse_document_frequencies = tuple(
            1.0 + math.log((1 + document_count) / (1 + document_frequency[term]))
            for term in self.vocabulary
        )

    def transform(self, text):
        """Return raw term counts multiplied by smoothed IDF in fitted order."""
        counts = Counter(content_terms(text))
        return tuple(
            counts[term] * weight
            for term, weight in zip(self.vocabulary, self.inverse_document_frequencies)
        )


def cosine_similarity(left, right):
    """Return cosine similarity for two equal-length real vectors."""
    if len(left) != len(right):
        raise ValueError("Cosine vectors must have the same dimension.")

    left_norm = math.hypot(*left)
    right_norm = math.hypot(*right)
    if not math.isfinite(left_norm) or not math.isfinite(right_norm):
        raise ValueError("Cosine vectors must have finite norms.")
    if not left_norm or not right_norm:
        return 0.0

    score = math.fsum(
        (left_value / left_norm) * (right_value / right_norm)
        for left_value, right_value in zip(left, right)
    )
    if math.isclose(abs(score), 1.0, rel_tol=0.0, abs_tol=1e-15):
        return math.copysign(1.0, score)
    return max(-1.0, min(1.0, score))
