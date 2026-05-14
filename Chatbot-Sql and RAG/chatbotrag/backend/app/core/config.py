from pydantic_settings import BaseSettings
from typing import List, Optional
import os


class Settings(BaseSettings):
    # Application settings
    app_name: str = "LLM Chatbot Platform"
    version: str = "1.0.0"
    host: str = os.getenv("HOST", "0.0.0.0")
    port: int = int(os.getenv("PORT", 8000))
    env: str = os.getenv("ENV", "development")
    debug: bool = os.getenv("DEBUG", "False").lower() == "true"
    reload: bool = os.getenv("RELOAD", "True").lower() == "true"

    # Database
    database_url: str = os.getenv("DATABASE_URL", "postgresql://user:password@localhost:5432/chatbot_db")
    sqlalchemy_echo: bool = os.getenv("SQLALCHEMY_ECHO", "True").lower() == "true"

    # Redis
    redis_url: str = os.getenv("REDIS_URL", "redis://localhost:6379/0")
    redis_cache_expiry: int = int(os.getenv("REDIS_CACHE_EXPIRY", 3600))

    # LLM Configuration
    openai_api_key: str = os.getenv("OPENAI_API_KEY", "")
    openai_model: str = os.getenv("OPENAI_MODEL", "gpt-4")
    openai_temperature: float = float(os.getenv("OPENAI_TEMPERATURE", 0.7))
    openai_max_tokens: int = int(os.getenv("OPENAI_MAX_TOKENS", 2048))

    # Embeddings
    embeddings_model: str = os.getenv("EMBEDDINGS_MODEL", "sentence-transformers/all-MiniLM-L6-v2")
    embeddings_dimension: int = int(os.getenv("EMBEDDINGS_DIMENSION", 384))

    # Vector Store (Pinecone)
    pinecone_api_key: str = os.getenv("PINECONE_API_KEY", "")
    pinecone_environment: str = os.getenv("PINECONE_ENVIRONMENT", "production")
    pinecone_index_name: str = os.getenv("PINECONE_INDEX_NAME", "chatbot-index")
    pinecone_namespace: str = os.getenv("PINECONE_NAMESPACE", "default")

    # Alternative: Weaviate
    weaviate_url: str = os.getenv("WEAVIATE_URL", "http://localhost:8080")
    weaviate_api_key: str = os.getenv("WEAVIATE_API_KEY", "")
    weaviate_class_name: str = os.getenv("WEAVIATE_CLASS_NAME", "ChatbotDocuments")

    # Vector Store Type
    vector_store_type: str = os.getenv("VECTOR_STORE_TYPE", "pinecone")  # pinecone, weaviate, faiss

    # Document Processing
    chunk_size: int = int(os.getenv("CHUNK_SIZE", 1000))
    chunk_overlap: int = int(os.getenv("CHUNK_OVERLAP", 200))
    max_document_size_mb: int = int(os.getenv("MAX_DOCUMENT_SIZE_MB", 50))

    # Authentication
    secret_key: str = os.getenv("SECRET_KEY", "your-secret-key-change-in-production")
    algorithm: str = os.getenv("ALGORITHM", "HS256")
    access_token_expire_minutes: int = int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", 60))
    refresh_token_expire_days: int = int(os.getenv("REFRESH_TOKEN_EXPIRE_DAYS", 7))

    # CORS
    allowed_origins: List[str] = [
        "http://localhost:3000",
        "http://localhost:8000",
        "http://127.0.0.1:3000",
        "http://127.0.0.1:8000",
    ]

    # AWS Configuration
    aws_region: str = os.getenv("AWS_REGION", "us-east-1")
    aws_access_key_id: str = os.getenv("AWS_ACCESS_KEY_ID", "")
    aws_secret_access_key: str = os.getenv("AWS_SECRET_ACCESS_KEY", "")
    aws_s3_bucket_name: str = os.getenv("AWS_S3_BUCKET_NAME", "chatbot-documents")
    aws_rds_endpoint: str = os.getenv("AWS_RDS_ENDPOINT", "")

    # Logging
    log_level: str = os.getenv("LOG_LEVEL", "INFO")
    log_file: str = os.getenv("LOG_FILE", "logs/chatbot.log")
    sentry_dsn: str = os.getenv("SENTRY_DSN", "")

    # Monitoring
    prometheus_enabled: bool = os.getenv("PROMETHEUS_ENABLED", "True").lower() == "true"
    metrics_port: int = int(os.getenv("METRICS_PORT", 9090))

    # RAG Configuration
    enable_rag: bool = os.getenv("ENABLE_RAG", "True").lower() == "true"
    enable_sql_agent: bool = os.getenv("ENABLE_SQL_AGENT", "True").lower() == "true"
    rag_search_limit: int = int(os.getenv("RAG_SEARCH_LIMIT", 5))
    rag_similarity_threshold: float = float(os.getenv("RAG_SIMILARITY_THRESHOLD", 0.7))

    # Rate Limiting
    rate_limit_requests: int = int(os.getenv("RATE_LIMIT_REQUESTS", 100))
    rate_limit_window_seconds: int = int(os.getenv("RATE_LIMIT_WINDOW_SECONDS", 60))

    # File Upload
    upload_directory: str = os.getenv("UPLOAD_DIRECTORY", "data/documents")
    allowed_extensions: List[str] = [".pdf", ".docx", ".txt", ".xlsx", ".pptx"]

    # Conversation Settings
    conversation_history_limit: int = int(os.getenv("CONVERSATION_HISTORY_LIMIT", 50))
    conversation_timeout_minutes: int = int(os.getenv("CONVERSATION_TIMEOUT_MINUTES", 30))

    # Testing
    test_database_url: str = os.getenv("TEST_DATABASE_URL", "sqlite:///./test.db")

    class Config:
        env_file = ".env"
        case_sensitive = False


settings = Settings()
