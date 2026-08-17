from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "3GPP Standards Intelligence Assistant"
    app_env: str = "development"

    qdrant_host: str = "localhost"
    qdrant_port: int = 6333
    qdrant_collection: str = "3gpp_chunks"

    embedding_model: str = "BAAI/bge-base-en-v1.5"
    reranker_model: str = "BAAI/bge-reranker-base"

    vector_top_k: int = 20
    bm25_top_k: int = 20
    rerank_top_k: int = 8

    rrf_k: int = 60

    min_retrieval_score: float = 0.35
    min_groundedness_score: float = 0.75

    llm_api_key: str = ""
    llm_base_url: str = ""
    llm_model: str = ""

    model_config = SettingsConfigDict(
        env_file=".env",
        case_sensitive=False,
        extra="ignore"
    )


settings = Settings()