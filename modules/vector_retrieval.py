"""Provider-local TF-IDF indexes and ranked passage retrieval."""

from modules.retrieval import VALID_PROVIDERS, filter_passages_by_provider
from modules.tfidf import TfidfVectorizer, cosine_similarity


class ProviderIndex:
    def __init__(self, passages, *, additional_scopes=(), normalizer=None):
        additional = {scope: [] for scope in additional_scopes}
        utility_passages = []
        for passage in passages:
            scope = passage.get("provider") if isinstance(passage, dict) else None
            if isinstance(scope, str) and scope in additional:
                additional[scope].append(passage)
            else:
                utility_passages.append(passage)
        self._indexes = {}
        self._normalizer = normalizer
        partitions = {provider: filter_passages_by_provider(utility_passages, provider) for provider in sorted(VALID_PROVIDERS)}
        for provider, provider_passages in (partitions | additional).items():
            texts = [normalizer(passage["text"]) if normalizer else passage["text"] for passage in provider_passages]
            vectorizer = TfidfVectorizer(texts)
            vectors = tuple(
                (dict(passage), vectorizer.transform(text))
                for passage, text in zip(provider_passages, texts, strict=True)
            )
            self._indexes[provider] = (vectorizer, vectors)

    def retrieve(self, question, provider, top_k=3):
        if not isinstance(provider, str):
            raise TypeError("Provider must be a string.")
        provider = provider.strip().upper()
        if provider not in self._indexes:
            raise ValueError("Unsupported provider.")
        if type(top_k) is not int or top_k < 1:
            raise ValueError("top_k must be a positive integer.")

        vectorizer, vectors = self._indexes[provider]
        query_vector = vectorizer.transform(self._normalizer(question) if self._normalizer else question)
        if not any(query_vector):
            return []

        matches = []
        for passage, vector in vectors:
            score = cosine_similarity(query_vector, vector)
            if score > 0:
                matches.append({**passage, "score": score})

        matches.sort(key=lambda passage: (-passage["score"], passage["passage_id"]))
        return matches[:top_k]
