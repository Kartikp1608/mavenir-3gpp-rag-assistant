def reciprocal_rank(
    results,
    expected_sections
):

    for rank, result in enumerate(
        results,
        start=1
    ):

        section = result[
            "document"
        ]["section"]

        if section in expected_sections:
            return 1.0 / rank

    return 0.0


def recall_at_k(
    results,
    expected_sections,
    k
):

    retrieved = {
        result["document"]["section"]
        for result in results[:k]
    }

    expected = set(
        expected_sections
    )

    return float(
        bool(
            retrieved.intersection(
                expected
            )
        )
    )


def hit_at_k(
    results,
    expected_sections,
    k
):

    return recall_at_k(
        results,
        expected_sections,
        k
    )