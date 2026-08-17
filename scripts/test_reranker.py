import sys

sys.path.append(".")

from app.retrieval.bm25_store import BM25Store
from app.retrieval.reranker import Reranker


def main():

    query = (
        "What is the RM-REGISTERED state?"
    )

    bm25 = BM25Store(
        "data/processed/ts_23_501.jsonl"
    )

    candidates = bm25.search(
        query,
        limit=10
    )

    reranker = Reranker()

    results = reranker.rerank(
        query,
        candidates,
        limit=5
    )

    print("=" * 80)
    print("RERANKER RESULTS")
    print("=" * 80)

    for rank, result in enumerate(
        results,
        start=1
    ):

        document = result["document"]

        print()
        print(
            f"Rank: {rank}"
        )

        print(
            f"Score: "
            f"{result['reranker_score']:.4f}"
        )

        print(
            f"Section: "
            f"{document['section']}"
        )

        print(
            f"Title: "
            f"{document['section_title']}"
        )

        print(
            f"Chunk: "
            f"{document['chunk_id']}"
        )

        print(
            f"Text: "
            f"{document['text'][:400]}"
        )


if __name__ == "__main__":
    main()