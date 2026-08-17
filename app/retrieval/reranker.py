from sentence_transformers import CrossEncoder


class Reranker:

    def __init__(
        self,
        model_name: str = "BAAI/bge-reranker-base"
    ):
        self.model = CrossEncoder(
            model_name
        )

    def rerank(
        self,
        query: str,
        results: list[dict],
        limit: int | None = None
    ):

        if not results:
            return []

        pairs = [
            (
                query,
                self._build_document_text(
                    result["document"]
                )
            )
            for result in results
        ]

        scores = self.model.predict(
            pairs,
            show_progress_bar=False
        )

        ranked = []

        for result, score in zip(
            results,
            scores
        ):

            item = result.copy()

            item["reranker_score"] = float(
                score
            )

            ranked.append(item)

        ranked.sort(
            key=lambda item: item[
                "reranker_score"
            ],
            reverse=True
        )

        if limit is None:
            return ranked

        return ranked[:limit]

    @staticmethod
    def _build_document_text(
        document: dict
    ) -> str:

        section_path = "\n".join(
            document.get(
                "section_path",
                []
            )
        )

        return (
            f"3GPP TS "
            f"{document.get('spec_number', '')}\n"
            f"Version: "
            f"{document.get('version', '')}\n"
            f"Release: "
            f"{document.get('release', '')}\n"
            f"Section: "
            f"{document.get('section', '')}\n"
            f"Section title: "
            f"{document.get('section_title', '')}\n"
            f"Section hierarchy:\n"
            f"{section_path}\n\n"
            f"{document.get('text', '')}"
        )