"""Provider-local TF-IDF indexes and ranked passage retrieval."""

from modules.retrieval import VALID_PROVIDERS, filter_passages_by_provider
from modules.tfidf import TfidfVectorizer, cosine_similarity


class ProviderIndex:
    def __init__(self, passages):
        self._indexes = {}
        for provider in sorted(VALID_PROVIDERS):
            provider_passages = filter_passages_by_provider(passages, provider)
            vectorizer = TfidfVectorizer(passage["text"] for passage in provider_passages)
            vectors = tuple(
                (dict(passage), vectorizer.transform(passage["text"]))
                for passage in provider_passages
            )
            self._indexes[provider] = (vectorizer, vectors)

    def retrieve(self, question, provider, top_k=3):
        if not isinstance(provider, str):
            raise TypeError("Provider must be a string.")
        provider = provider.strip().upper()
        if provider not in VALID_PROVIDERS:
            raise ValueError("Unsupported provider.")
        if type(top_k) is not int or top_k < 1:
            raise ValueError("top_k must be a positive integer.")

        vectorizer, vectors = self._indexes[provider]
        query_vector = vectorizer.transform(question)
        if not any(query_vector):
            return []

        matches = []
        for passage, vector in vectors:
            score = cosine_similarity(query_vector, vector)
            if score > 0:
                matches.append({**passage, "score": score})

        matches.sort(key=lambda passage: (-passage["score"], passage["passage_id"]))
        return matches[:top_k]
