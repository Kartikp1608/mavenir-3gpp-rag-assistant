import json
from pathlib import Path
import sys

from qdrant_client.models import PointStruct

sys.path.append(
    str(Path(__file__).resolve().parents[1])
)

from app.retrieval.embedder import (
    EmbeddingService
)

from app.retrieval.vector_store import (
    QdrantVectorStore
)


INPUT_PATH = Path(
    "data/processed/ts_23_501.jsonl"
)


def load_chunks():

    with INPUT_PATH.open(
        "r",
        encoding="utf-8"
    ) as file:

        return [
            json.loads(line)
            for line in file
            if line.strip()
        ]


def main():

    chunks = load_chunks()

    print(
        f"Loaded {len(chunks)} chunks"
    )

    embedder = EmbeddingService()

    texts = [
        chunk["retrieval_text"]
        for chunk in chunks
    ]

    embeddings = (
        embedder.embed_documents(
            texts
        )
    )

    vector_size = len(
        embeddings[0]
    )

    print(
        f"Embedding dimension: "
        f"{vector_size}"
    )

    store = QdrantVectorStore()

    store.create_collection(
        vector_size
    )

    points = []

    for index, (
        chunk,
        embedding
    ) in enumerate(
        zip(
            chunks,
            embeddings
        )
    ):

        point = PointStruct(
            id=index,
            vector=embedding,
            payload={
                "chunk_id": chunk["chunk_id"],
                "text": chunk["text"],
                "spec_number": chunk[
                    "spec_number"
                ],
                "version": chunk[
                    "version"
                ],
                "release": chunk[
                    "release"
                ],
                "section": chunk[
                    "section"
                ],
                "section_title": chunk[
                    "section_title"
                ],
                "section_path": chunk[
                    "section_path"
                ],
                "content_type": chunk[
                    "content_type"
                ],
                "source": chunk[
                    "source"
                ]
            }
        )

        points.append(point)

    store.upsert(points)

    print(
        f"Indexed {len(points)} chunks"
    )


if __name__ == "__main__":
    main()