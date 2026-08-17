import sys

sys.path.append(".")

from app.retrieval.bm25_store import BM25Store


def main():

    query = (
        "What is the RM-REGISTERED state?"
    )

    store = BM25Store(
        "data/processed/ts_23_501.jsonl"
    )

    results = store.search(
        query,
        limit=5
    )

    for result in results:

        document = result["document"]

        print("=" * 80)

        print(
            f"Rank: {result['rank']}"
        )

        print(
            f"Score: {result['score']:.4f}"
        )

        print(
            f"Chunk: "
            f"{document['chunk_id']}"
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
            f"Text: "
            f"{document['text'][:500]}"
        )


if __name__ == "__main__":
    main()