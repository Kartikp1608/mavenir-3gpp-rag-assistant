import json
import sys
from pathlib import Path

sys.path.append(".")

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

from app.retrieval.reranker import (
    Reranker
)

from app.evaluation.retrieval_metrics import (
    recall_at_k,
    reciprocal_rank
)


QUESTIONS_PATH = Path(
    "eval/questions.jsonl"
)


def load_questions():

    with QUESTIONS_PATH.open(
        "r",
        encoding="utf-8"
    ) as file:

        return [
            json.loads(line)
            for line in file
            if line.strip()
        ]


def dense_search(
    query,
    embedder,
    store,
    limit=20
):

    vector = embedder.embed_query(
        query
    )

    results = store.search(
        vector,
        limit=limit
    )

    return [
        {
            "document": result.payload,
            "score": float(
                result.score
            )
        }
        for result in results
    ]


def bm25_search(
    query,
    store,
    limit=20
):

    return store.search(
        query,
        limit=limit
    )


def main():

    questions = load_questions()

    embedder = EmbeddingService()

    vector_store = QdrantVectorStore()

    bm25_store = BM25Store(
        "data/processed/ts_23_501.jsonl"
    )

    fusion = ReciprocalRankFusion()

    reranker = Reranker()

    metrics = {
        "dense": [],
        "bm25": [],
        "hybrid": [],
        "reranked": []
    }

    for question in questions:

        query = question["question"]

        expected = question[
            "expected_sections"
        ]

        dense = dense_search(
            query,
            embedder,
            vector_store
        )

        bm25 = bm25_search(
            query,
            bm25_store
        )

        hybrid = fusion.fuse(
            [
                dense,
                bm25
            ],
            limit=20
        )

        reranked = reranker.rerank(
            query,
            hybrid,
            limit=None
        )

        metrics["dense"].append(
            {
                "mrr": reciprocal_rank(
                    dense,
                    expected
                ),
                "r1": recall_at_k(
                    dense,
                    expected,
                    1
                ),
                "r5": recall_at_k(
                    dense,
                    expected,
                    5
                ),
                "r10": recall_at_k(
                    dense,
                    expected,
                    10
                )
            }
        )

        metrics["bm25"].append(
            {
                "mrr": reciprocal_rank(
                    bm25,
                    expected
                ),
                "r1": recall_at_k(
                    bm25,
                    expected,
                    1
                ),
                "r5": recall_at_k(
                    bm25,
                    expected,
                    5
                ),
                "r10": recall_at_k(
                    bm25,
                    expected,
                    10
                )
            }
        )

        metrics["hybrid"].append(
            {
                "mrr": reciprocal_rank(
                    hybrid,
                    expected
                ),
                "r1": recall_at_k(
                    hybrid,
                    expected,
                    1
                ),
                "r5": recall_at_k(
                    hybrid,
                    expected,
                    5
                ),
                "r10": recall_at_k(
                    hybrid,
                    expected,
                    10
                )
            }
        )

        metrics["reranked"].append(
            {
                "mrr": reciprocal_rank(
                    reranked,
                    expected
                ),
                "r1": recall_at_k(
                    reranked,
                    expected,
                    1
                ),
                "r5": recall_at_k(
                    reranked,
                    expected,
                    5
                ),
                "r10": recall_at_k(
                    reranked,
                    expected,
                    10
                )
            }
        )

    print()
    print("=" * 80)
    print("RETRIEVAL EVALUATION")
    print("=" * 80)

    for method, values in metrics.items():

        count = len(values)

        avg_mrr = sum(
            item["mrr"]
            for item in values
        ) / count

        r1 = sum(
            item["r1"]
            for item in values
        ) / count

        r5 = sum(
            item["r5"]
            for item in values
        ) / count

        r10 = sum(
            item["r10"]
            for item in values
        ) / count

        print()
        print(method.upper())

        print(
            f"MRR@10: {avg_mrr:.4f}"
        )

        print(
            f"Recall@1: {r1:.4f}"
        )

        print(
            f"Recall@5: {r5:.4f}"
        )

        print(
            f"Recall@10: {r10:.4f}"
        )


if __name__ == "__main__":
    main()