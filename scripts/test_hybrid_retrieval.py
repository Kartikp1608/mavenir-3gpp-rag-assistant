import sys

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


def main():

    query = (
        "What is the RM-REGISTERED state?"
    )

    embedder = EmbeddingService()

    vector = embedder.embed_query(
        query
    )

    vector_store = QdrantVectorStore()

    dense_results = (
        vector_store.search(
            vector,
            limit=20
        )
    )

    dense = []

    for rank, result in enumerate(
        dense_results,
        start=1
    ):

        dense.append(
            {
                "document": result.payload,
                "score": result.score,
                "rank": rank
            }
        )

    bm25_store = BM25Store(
        "data/processed/ts_23_501.jsonl"
    )

    bm25_results = bm25_store.search(
        query,
        limit=20
    )

    fusion = ReciprocalRankFusion()

    results = fusion.fuse(
        [
            dense,
            bm25_results
        ],
        limit=10
    )

    print("=" * 80)

    print(
        f"QUERY: {query}"
    )

    print("=" * 80)

    for rank, result in enumerate(
        results,
        start=1
    ):

        document = result["document"]

        print(
            f"\nRank: {rank}"
        )

        print(
            f"RRF Score: "
            f"{result['score']:.6f}"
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
            f"{document['text'][:300]}"
        )


if __name__ == "__main__":
    main()