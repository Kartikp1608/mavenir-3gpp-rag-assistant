from dataclasses import dataclass

from app.retrieval.embedder import (
    EmbeddingService
)

from app.retrieval.vector_store import (
    QdrantVectorStore
)

from app.retrieval.bm25_store import (
    BM25Store
)

from app.retrieval.fusion import (
    ReciprocalRankFusion
)

from app.retrieval.query_analyzer import (
    QueryAnalyzer,
    QueryAnalysis
)


@dataclass
class RetrievalResult:
    chunk_id: str
    text: str
    retrieval_text: str
    section: str
    section_title: str
    section_path: list[str]
    spec_number: str
    version: str
    release: str
    score: float
    retrieval_method: str


class HybridRetriever:

    def __init__(
        self,
        dataset_path: str,
        vector_store: QdrantVectorStore
    ):

        self.embedder = (
            EmbeddingService()
        )

        self.vector_store = (
            vector_store
        )

        self.bm25 = BM25Store(
            dataset_path
        )

        self.fusion = (
            ReciprocalRankFusion()
        )

        self.query_analyzer = (
            QueryAnalyzer()
        )

    def retrieve(
        self,
        query: str,
        limit: int = 8,
        candidate_limit: int = 20
    ):

        analysis = (
            self.query_analyzer.analyze(
                query
            )
        )

        dense = self._dense_search(
            query,
            candidate_limit
        )

        lexical = self._bm25_search(
            query,
            candidate_limit
        )

        fused = self.fusion.fuse(
            [
                dense,
                lexical
            ],
            limit=candidate_limit
        )

        results = []

        for result in fused[:limit]:

            document = result[
                "document"
            ]

            results.append(
                RetrievalResult(
                    chunk_id=document[
                        "chunk_id"
                    ],
                    text=document[
                        "text"
                    ],
                    retrieval_text=document.get(
                        "retrieval_text",
                        document["text"]
                    ),
                    section=document[
                        "section"
                    ],
                    section_title=document[
                        "section_title"
                    ],
                    section_path=document[
                        "section_path"
                    ],
                    spec_number=document[
                        "spec_number"
                    ],
                    version=document[
                        "version"
                    ],
                    release=document[
                        "release"
                    ],
                    score=result[
                        "score"
                    ],
                    retrieval_method="hybrid"
                )
            )

        return analysis, results

    def _dense_search(
        self,
        query: str,
        limit: int
    ):

        vector = (
            self.embedder.embed_query(
                query
            )
        )

        results = (
            self.vector_store.search(
                vector,
                limit=limit
            )
        )

        return [
            {
                "document": result.payload,
                "score": float(
                    result.score
                ),
                "rank": rank
            }
            for rank, result in enumerate(
                results,
                start=1
            )
        ]

    def _bm25_search(
        self,
        query: str,
        limit: int
    ):

        return self.bm25.search(
            query,
            limit=limit
        )