import os

from dotenv import load_dotenv
from qdrant_client import QdrantClient
from qdrant_client.models import (
    Distance,
    PointStruct,
    VectorParams
)


load_dotenv()


class QdrantVectorStore:

    def __init__(self):

        host = os.getenv(
            "QDRANT_HOST",
            "localhost"
        )

        port = int(
            os.getenv(
                "QDRANT_PORT",
                "6333"
            )
        )

        collection_name = os.getenv(
            "QDRANT_COLLECTION",
            "3gpp_chunks"
        )

        self.client = QdrantClient(
            host=host,
            port=port
        )

        self.collection_name = (
            collection_name
        )

    def create_collection(
        self,
        vector_size: int
    ):

        collections = (
            self.client.get_collections()
        )

        existing = {
            collection.name
            for collection
            in collections.collections
        }

        if self.collection_name in existing:
            return

        self.client.create_collection(
            collection_name=self.collection_name,
            vectors_config=VectorParams(
                size=vector_size,
                distance=Distance.COSINE
            )
        )

    def upsert(
        self,
        points: list[PointStruct]
    ):

        self.client.upsert(
            collection_name=self.collection_name,
            points=points
        )

    def search(
        self,
        vector: list[float],
        limit: int = 10
    ):

        return self.client.query_points(
            collection_name=self.collection_name,
            query=vector,
            limit=limit
        ).points