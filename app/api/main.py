from fastapi import FastAPI
from pydantic import BaseModel

from app.generation.llm import GeminiProvider
from app.retrieval.retriever import HybridRetriever
from app.retrieval.vector_store import QdrantVectorStore
from app.services.rag_service import RAGService


app = FastAPI(
    title="3GPP Grounded RAG",
    description="Evidence-grounded question answering over 3GPP specifications",
    version="1.0.0"
)


class QueryRequest(BaseModel):
    question: str


vector_store = QdrantVectorStore()

retriever = HybridRetriever(
    dataset_path="data/processed/ts_23_501.jsonl",
    vector_store=vector_store
)

llm = GeminiProvider()

rag_service = RAGService(
    retriever=retriever,
    llm=llm
)


@app.get("/health")
def health():
    return {
        "status": "ok"
    }


@app.post("/query")
def query(request: QueryRequest):

    return rag_service.answer(
        request.question
    )