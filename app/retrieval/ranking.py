class TechnicalTermBoost:

    def __init__(
        self,
        boost: float = 0.05
    ):
        self.boost = boost

    def apply(
        self,
        results,
        technical_terms
    ):

        ranked = []

        for result in results:

            document = result["document"]

            text = " ".join(
                [
                    document.get(
                        "section_title",
                        ""
                    ),
                    document.get(
                        "text",
                        ""
                    )
                ]
            ).lower()

            boost = 0.0

            for term in technical_terms:

                if term in text:
                    boost += self.boost

            result["score"] += boost

            ranked.append(result)

        return sorted(
            ranked,
            key=lambda item: item["score"],
            reverse=True
        )