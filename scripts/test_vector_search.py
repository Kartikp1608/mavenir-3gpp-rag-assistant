import sys

sys.path.append(
    "."
)

from app.retrieval.embedder import (
    EmbeddingService
)

from app.retrieval.vector_store import (
    QdrantVectorStore
)


def main():

    query = (
        "What is the RM-REGISTERED state?"
    )

    embedder = EmbeddingService()

    vector = embedder.embed_query(
        query
    )

    store = QdrantVectorStore()

    results = store.search(
        vector,
        limit=5
    )

    for rank, result in enumerate(
        results,
        start=1
    ):

        payload = result.payload

        print("=" * 80)

        print(
            f"Rank: {rank}"
        )

        print(
            f"Score: {result.score:.4f}"
        )

        print(
            f"Chunk: "
            f"{payload['chunk_id']}"
        )

        print(
            f"Section: "
            f"{payload['section']}"
        )

        print(
            f"Title: "
            f"{payload['section_title']}"
        )

        print(
            f"Text: "
            f"{payload['text'][:500]}"
        )


if __name__ == "__main__":
    main()