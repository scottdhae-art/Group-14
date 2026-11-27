# ==================================================
# EIDO INFORMATION RETRIEVAL EVALUATION
# ==================================================


# ==================================================
# 1. EVALUATION INPUT VALIDATION
# ==================================================

def validate_evaluation_inputs(
    retrieved_ids,
    relevant_ids,
    k
):
    """
    Validate retrieval evaluation inputs.
    """

    if not isinstance(retrieved_ids, list):
        raise TypeError(
            "Retrieved IDs must be stored in a list."
        )

    if not isinstance(relevant_ids, (list, set)):
        raise TypeError(
            "Relevant IDs must be stored in a list or set."
        )

    if type(k) is not int or k <= 0:
        raise ValueError(
            "k must be a positive integer."
        )

    for passage_id in list(retrieved_ids) + list(relevant_ids):

        if not isinstance(passage_id, str) or not passage_id.strip():
            raise ValueError(
                "Passage IDs must be non-empty strings."
            )

    if len(retrieved_ids) != len(set(retrieved_ids)):
        raise ValueError(
            "Retrieved passage IDs must be unique."
        )

    return True


# ==================================================
# 2. PRECISION AT K
# ==================================================

def precision_at_k(retrieved_ids, relevant_ids, k=3):
    """
    Calculate Precision@K.
    """

    validate_evaluation_inputs(
        retrieved_ids,
        relevant_ids,
        k
    )

    retrieved = set(retrieved_ids[:k])

    relevant = set(relevant_ids)

    matching = retrieved & relevant

    return len(matching) / k


# ==================================================
# 3. RECALL AT K
# ==================================================

def recall_at_k(retrieved_ids, relevant_ids, k=3):
    """
    Calculate Recall@K.
    """

    validate_evaluation_inputs(
        retrieved_ids,
        relevant_ids,
        k
    )

    retrieved = set(retrieved_ids[:k])

    relevant = set(relevant_ids)

    if not relevant:
        return 0.0

    matching = retrieved & relevant

    return len(matching) / len(relevant)


# ==================================================
# 4. HIT AT K
# ==================================================

def hit_at_k(retrieved_ids, relevant_ids, k=3):
    """
    Return 1 if at least one relevant passage
    appears within the first K results.
    """

    validate_evaluation_inputs(
        retrieved_ids,
        relevant_ids,
        k
    )

    retrieved = set(retrieved_ids[:k])

    relevant = set(relevant_ids)

    matching = retrieved & relevant

    if matching:
        return 1

    return 0


# ==================================================
# 5. RECIPROCAL RANK
# ==================================================

def reciprocal_rank(retrieved_ids, relevant_ids, k=3):
    """
    Calculate the reciprocal rank of the first
    relevant passage within the first K results.
    """

    validate_evaluation_inputs(
        retrieved_ids,
        relevant_ids,
        k
    )

    relevant = set(relevant_ids)

    for rank, passage_id in enumerate(
        retrieved_ids[:k],
        start=1
    ):

        if passage_id in relevant:

            return 1 / rank

    return 0.0


# ==================================================
# 6. EVALUATE INDIVIDUAL QUESTION
# ==================================================

def evaluate_question(retrieved_ids, relevant_ids, k=3):
    """
    Calculate retrieval metrics for one question.
    """

    return {
        "precision": precision_at_k(
            retrieved_ids,
            relevant_ids,
            k
        ),

        "recall": recall_at_k(
            retrieved_ids,
            relevant_ids,
            k
        ),

        "hit": hit_at_k(
            retrieved_ids,
            relevant_ids,
            k
        ),

        "reciprocal_rank": reciprocal_rank(
            retrieved_ids,
            relevant_ids,
            k
        )
    }