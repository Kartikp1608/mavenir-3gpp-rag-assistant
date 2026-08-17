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


def contains_expected(
    results,
    expected,
    k
):

    sections = {
        result["document"]["section"]
        for result in results[:k]
    }

    return bool(
        sections.intersection(
            expected
        )
    )


def find_rank(
    results,
    expected
):

    for rank, result in enumerate(
        results,
        start=1
    ):

        if (
            result["document"]["section"]
            in expected
        ):
            return rank

    return None


def main():

    questions = load_questions()

    embedder = EmbeddingService()

    vector_store = QdrantVectorStore()

    bm25_store = BM25Store(
        "data/processed/ts_23_501.jsonl"
    )

    fusion = ReciprocalRankFusion()

    reranker = Reranker()

    for question in questions:

        query = question["question"]

        expected = set(
            question["expected_sections"]
        )

        vector = embedder.embed_query(
            query
        )

        dense_results = (
            vector_store.search(
                vector,
                limit=20
            )
        )

        dense = [
            {
                "document": result.payload,
                "score": float(
                    result.score
                )
            }
            for result in dense_results
        ]

        bm25 = bm25_store.search(
            query,
            limit=20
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

        hybrid_rank = find_rank(
            hybrid,
            expected
        )

        reranked_rank = find_rank(
            reranked,
            expected
        )

        hybrid_hit = contains_expected(
            hybrid,
            expected,
            5
        )

        reranked_hit = contains_expected(
            reranked,
            expected,
            5
        )

        if hybrid_hit and not reranked_hit:

            print("=" * 80)

            print(
                f"ID: {question['id']}"
            )

            print(
                f"QUERY: {query}"
            )

            print(
                f"EXPECTED: "
                f"{sorted(expected)}"
            )

            print(
                f"HYBRID RANK: "
                f"{hybrid_rank}"
            )

            print(
                f"RERANKER RANK: "
                f"{reranked_rank}"
            )

            print(
                "\nHybrid top 5:"
            )

            for rank, result in enumerate(
                hybrid[:5],
                start=1
            ):

                document = result[
                    "document"
                ]

                print(
                    f"{rank}. "
                    f"{document['section']} "
                    f"{document['section_title']}"
                )

            print(
                "\nReranked top 5:"
            )

            for rank, result in enumerate(
                reranked[:5],
                start=1
            ):

                document = result[
                    "document"
                ]

                print(
                    f"{rank}. "
                    f"{document['section']} "
                    f"{document['section_title']} "
                    f"score="
                    f"{result['reranker_score']:.4f}"
                )


if __name__ == "__main__":
    main()