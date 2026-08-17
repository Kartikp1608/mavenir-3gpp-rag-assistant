import json
from pathlib import Path

from rank_bm25 import BM25Okapi


class BM25Store:

    def __init__(
        self,
        dataset_path: str
    ):

        self.dataset_path = Path(
            dataset_path
        )

        self.documents = []
        self.bm25 = None

    def load(self):

        with self.dataset_path.open(
            "r",
            encoding="utf-8"
        ) as file:

            self.documents = [
                json.loads(line)
                for line in file
                if line.strip()
            ]

        tokenized = [
            self._tokenize(
                document["text"]
            )
            for document in self.documents
        ]

        self.bm25 = BM25Okapi(
            tokenized
        )

    def search(
        self,
        query: str,
        limit: int = 10
    ):

        if self.bm25 is None:
            self.load()

        tokens = self._tokenize(
            query
        )

        scores = self.bm25.get_scores(
            tokens
        )

        ranked_indices = sorted(
            range(len(scores)),
            key=lambda index: scores[index],
            reverse=True
        )[:limit]

        return [
            {
                "document": self.documents[index],
                "score": float(scores[index]),
                "rank": rank
            }
            for rank, index in enumerate(
                ranked_indices,
                start=1
            )
        ]

    @staticmethod
    def _tokenize(
        text: str
    ) -> list[str]:

        import re

        return re.findall(
            r"[A-Za-z]+(?:[-_][A-Za-z0-9]+)*|\d+(?:\.\d+)*",
            text.lower()
        )