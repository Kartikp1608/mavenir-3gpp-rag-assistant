from collections import defaultdict


class ReciprocalRankFusion:

    def __init__(
        self,
        k: int = 60
    ):
        self.k = k

    def fuse(
        self,
        result_lists: list[list[dict]],
        limit: int = 10
    ):

        scores = defaultdict(float)
        documents = {}

        for results in result_lists:

            for rank, result in enumerate(
                results,
                start=1
            ):

                document = self._document(
                    result
                )

                chunk_id = document[
                    "chunk_id"
                ]

                scores[chunk_id] += (
                    1
                    / (
                        self.k
                        + rank
                    )
                )

                documents[
                    chunk_id
                ] = document

        ranked = sorted(
            scores.items(),
            key=lambda item: item[1],
            reverse=True
        )

        return [
            {
                "document": documents[
                    chunk_id
                ],
                "score": score
            }
            for chunk_id, score in ranked[:limit]
        ]

    @staticmethod
    def _document(
        result: dict
    ) -> dict:

        if "document" in result:
            return result["document"]

        return result