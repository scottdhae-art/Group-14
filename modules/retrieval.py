import re


# ==================================================
# SUPPORTED UTILITY PROVIDERS
# ==================================================

VALID_PROVIDERS = {
    "JPS",
    "NWC",
    "FLOW",
    "DIGICEL"
}


# ==================================================
# 1. TEXT PREPROCESSING AND TOKENISATION
# ==================================================

def preprocess_text(text):
    """
    Convert text into lowercase word tokens.
    Remove punctuation and preserve words and numbers.
    """

    if not isinstance(text, str):
        raise TypeError("Input text must be a string.")

    text = text.lower()

    tokens = re.findall(r"\b\w+\b", text)

    return tokens


# ==================================================
# 2. KEYWORD RELEVANCE SCORING
# ==================================================

def keyword_similarity(question, passage):
    """
    Calculate keyword relevance between a customer
    question and a document passage.

    Return a score between 0.0 and 1.0.
    """

    question_tokens = set(preprocess_text(question))

    passage_tokens = set(preprocess_text(passage))

    if not question_tokens or not passage_tokens:
        return 0.0

    matching_tokens = question_tokens & passage_tokens

    score = len(matching_tokens) / len(question_tokens)

    return score


# ==================================================
# 3. PASSAGE RANKING
# ==================================================

def rank_passages(question, passages, top_k=3):
    """
    Rank knowledge-base passages using keyword similarity.

    Preserve the original source metadata.
    """

    if not isinstance(question, str):
        raise TypeError("Question must be a string.")

    if not isinstance(passages, list):
        raise TypeError("Passages must be stored in a list.")

    if type(top_k) is not int or top_k <= 0:
        raise ValueError("top_k must be a positive integer.")

    ranked_passages = []

    for passage in passages:

        if not isinstance(passage, dict):
            raise TypeError(
                "Each passage must be a dictionary."
            )

        if "text" not in passage:
            raise ValueError(
                "Passage is missing its text field."
            )

        score = keyword_similarity(
            question,
            passage["text"]
        )

        if score <= 0:
            continue

        ranked_passage = passage.copy()

        ranked_passage["score"] = score

        ranked_passages.append(ranked_passage)

    ranked_passages.sort(
        key=lambda passage: passage["score"],
        reverse=True
    )

    return ranked_passages[:top_k]


# ==================================================
# 4. PROVIDER-SPECIFIC FILTERING
# ==================================================

def filter_passages_by_provider(passages, provider):
    """
    Return passages belonging exclusively to the
    selected utility provider.
    """

    # Validate the selected provider

    if not isinstance(provider, str):
        raise TypeError("Provider must be a string.")

    # Normalise the provider name

    provider = provider.strip().upper()

    # Verify that the provider is supported

    if provider not in VALID_PROVIDERS:
        raise ValueError(
            f"Unsupported provider: {provider}"
        )

    # Validate the passage collection

    if not isinstance(passages, list):
        raise TypeError(
            "Passages must be stored in a list."
        )

    filtered_passages = []

    # Examine each knowledge-base passage

    for passage in passages:

        if not isinstance(passage, dict):
            raise TypeError(
                "Each passage must be a dictionary."
            )

        if "provider" not in passage:
            raise ValueError(
                "Passage is missing its provider field."
            )

        passage_provider = passage["provider"]

        if not isinstance(passage_provider, str):
            raise TypeError(
                "Passage provider must be a string."
            )

        passage_provider = passage_provider.strip().upper()

        if passage_provider not in VALID_PROVIDERS:
            raise ValueError(
                f"Invalid passage provider: {passage_provider}"
            )

        # Include only the selected provider

        if passage_provider == provider:

            filtered_passages.append(passage)

    return filtered_passages


# ==================================================
# 5. PROVIDER-SPECIFIC BASELINE RETRIEVAL
# ==================================================

def retrieve_by_provider(
    question,
    passages,
    provider,
    top_k=3
):
    """
    Retrieve the highest-ranking passages belonging
    exclusively to the selected utility provider.
    """

    # Filter passages before calculating relevance

    provider_passages = filter_passages_by_provider(
        passages,
        provider
    )

    # Rank only passages from the selected provider

    results = rank_passages(
        question,
        provider_passages,
        top_k
    )

    return results