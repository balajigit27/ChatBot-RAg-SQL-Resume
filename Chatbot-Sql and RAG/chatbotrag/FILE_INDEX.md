# 📋 Project File Index

## Project Overview
This document provides a complete file structure and description of the LLM Chatbot Platform.

---

## 📂 Directory Structure

### Root Files
| File | Purpose |
|------|---------|
| `README.md` | Main project documentation |
| `PROJECT_SUMMARY.md` | Executive summary and overview |
| `API_DOCUMENTATION.md` | Complete API reference |
| `DEVELOPMENT.md` | Development guide and setup |
| `requirements.txt` | Python dependencies |
| `.env.example` | Environment variables template |
| `.gitignore` | Git ignore rules |
| `Dockerfile` | Container image definition |
| `docker-compose.yml` | Multi-container orchestration |
| `Makefile` | Development command shortcuts |
| `run.py` | Application startup script |

---

## 📁 Backend Application (`backend/app/`)

### Core Files
```
backend/app/
├── main.py                     # FastAPI application entry point
├── __init__.py                 # Package initialization
```

### API Endpoints (`backend/app/api/`)
```
api/
├── __init__.py                # Export routers
├── auth.py                    # Authentication endpoints (register, login, refresh)
├── conversations.py           # Conversation management endpoints
├── knowledge_bases.py         # Knowledge base & document endpoints
└── dependencies.py            # Dependency injection (get_current_user, etc.)
```

**Endpoints:**
- Authentication: Register, Login, Refresh Token
- Conversations: CRUD operations, chat messaging
- Knowledge Bases: Create, upload documents, manage

### Core Configuration (`backend/app/core/`)
```
core/
├── __init__.py               # Export core modules
├── config.py                 # Settings management (all env vars)
└── security.py               # JWT token generation & verification, password hashing
```

### Database Setup (`backend/app/db/`)
```
db/
├── __init__.py              # Export database utilities
├── base.py                  # SQLAlchemy engine, session factory
└── init_db.py              # Database table creation
```

### Database Models (`backend/app/models/`)
```
models/
├── __init__.py              # Export all models
├── user.py                  # User model
├── conversation.py          # Conversation & ConversationMessage models
├── document.py              # Document & DocumentChunk models
└── knowledge_base.py        # KnowledgeBase & KnowledgeBaseDocument models
```

**Models:**
- User: username, email, hashed_password, is_active, is_superuser
- Conversation: title, description, user_id, message history
- ConversationMessage: role, content, metadata, timestamps
- Document: filename, file_path, content_hash, processing status
- DocumentChunk: content, embedding_id, metadata, similarity_score
- KnowledgeBase: name, description, is_public, creator_id

### API Schemas (`backend/app/schemas/`)
```
schemas/
├── __init__.py              # Export all schemas
├── user.py                  # UserCreate, UserResponse, TokenResponse, LoginRequest
├── conversation.py          # ConversationCreate, ChatRequest, ChatResponse, etc.
└── knowledge_base.py        # KnowledgeBaseCreate, DocumentUploadResponse, etc.
```

### Business Logic (`backend/app/services/`)
```
services/
├── __init__.py                      # Export all services
├── llm_service.py                   # LangChain LLM integration
├── rag_service.py                   # Embeddings, document processing, vector stores
├── sql_service.py                   # Database query execution
├── conversation_service.py          # Conversation management logic
└── knowledge_base_service.py        # Document upload & processing
```

**Service Classes:**
- `LLMService`: Generate responses with LangChain/OpenAI
- `EmbeddingService`: Generate text embeddings
- `DocumentProcessingService`: Load and chunk documents
- `VectorStoreService`: Manage vector store (Pinecone/Weaviate/FAISS)
- `SQLService`: Execute and validate SQL queries
- `ConversationService`: Manage conversations and chat flow
- `KnowledgeBaseService`: Manage documents and knowledge bases

### Tests (`backend/tests/`)
```
tests/
├── __init__.py
└── test_api.py              # API endpoint tests (health, auth, chat)
```

---

## 📄 Sample Documents (`data/documents/`)

| Document | Content |
|----------|---------|
| `sample_database_schema.md` | Database tables and sample queries |
| `company_policies.md` | Privacy policy, security, business continuity |
| `system_architecture.md` | Technical architecture overview |

---

## 🚀 Deployment Files (`deployment/`)

| File | Purpose |
|------|---------|
| `cloudformation.yml` | AWS infrastructure (VPC, RDS, ElastiCache, S3, ECS) |

---

## 🛠️ Scripts (`scripts/`)

| Script | Purpose |
|--------|---------|
| `deploy_aws.sh` | AWS CloudFormation deployment automation |
| `init_db.sh` | Database initialization script |
| `seed_data.py` | Populate sample data (demo user, KB) |

---

## 🎯 Quick Reference

### Starting the Application

```bash
# Development
python run.py

# Docker
docker-compose up -d

# Specific
cd backend && uvicorn app.main:app --reload
```

### Key Configuration Files

- `.env.example` - All environment variables needed
- `backend/app/core/config.py` - Configuration management
- `docker-compose.yml` - Service configuration

### Database

- Models: `backend/app/models/`
- Initialization: `backend/app/db/init_db.py`
- Schemas: `backend/app/schemas/`

### API Endpoints

- Authentication: `backend/app/api/auth.py`
- Chat: `backend/app/api/conversations.py`
- Documents: `backend/app/api/knowledge_bases.py`

### AI Services

- LLM: `backend/app/services/llm_service.py`
- RAG: `backend/app/services/rag_service.py`
- SQL: `backend/app/services/sql_service.py`

---

## 📊 File Statistics

| Category | Count | Examples |
|----------|-------|----------|
| Python Files | 20+ | models, services, api routes |
| Configuration | 3 | .env.example, config.py, settings |
| Documentation | 5 | README.md, API_DOCUMENTATION.md |
| Docker | 2 | Dockerfile, docker-compose.yml |
| AWS | 1 | cloudformation.yml |
| Deployment | 2 | deploy_aws.sh, init_db.sh |
| Tests | 1 | test_api.py |
| Data | 3 | sample documents |

---

## 🔗 Dependencies Overview

### Core Framework
- `fastapi` - Web framework
- `uvicorn` - ASGI server
- `pydantic` - Data validation

### Database
- `sqlalchemy` - ORM
- `psycopg2` - PostgreSQL driver
- `alembic` - Migrations (optional)

### AI/ML
- `langchain` - LLM orchestration
- `langchain-openai` - OpenAI integration
- `langchain-community` - Document loaders
- `openai` - GPT-4 API
- `sentence-transformers` - Embeddings

### Vector Stores
- `pinecone-client` - Pinecone support
- `weaviate-client` - Weaviate support

### Caching/Storage
- `redis` - Cache backend
- `boto3` - AWS S3 support (optional)

### Security
- `python-jose` - JWT handling
- `passlib` - Password hashing
- `bcrypt` - Bcrypt hashing

### Testing
- `pytest` - Testing framework

---

## 🎓 Code Examples

### Using the LLM Service
```python
from app.services import LLMService

llm = LLMService()
response = llm.generate_response("What is AI?")
```

### Using RAG Service
```python
from app.services import VectorStoreService

vector_store = VectorStoreService()
results = vector_store.search("machine learning", top_k=5)
```

### Creating an API Endpoint
```python
from fastapi import APIRouter, Depends
from app.api.dependencies import get_current_user

router = APIRouter()

@router.get("/profile")
async def get_profile(user = Depends(get_current_user)):
    return {"username": user.username}
```

---

## 🚀 Deployment Checklist

- [ ] Update `.env` with production values
- [ ] Run database migrations
- [ ] Seed initial data
- [ ] Build Docker image
- [ ] Test locally with docker-compose
- [ ] Deploy to AWS using CloudFormation
- [ ] Verify all endpoints
- [ ] Set up monitoring/logging
- [ ] Configure backups
- [ ] Enable security features

---

## 📞 File Organization Tips

**For quick navigation:**
1. API routes → `backend/app/api/`
2. Business logic → `backend/app/services/`
3. Database models → `backend/app/models/`
4. Configuration → `backend/app/core/`
5. Settings → `.env` and `backend/app/core/config.py`

**For development:**
1. Main app → `backend/app/main.py`
2. Start script → `run.py`
3. Dependencies → `requirements.txt`
4. Docker setup → `docker-compose.yml`

**For deployment:**
1. AWS infrastructure → `deployment/cloudformation.yml`
2. Deployment script → `scripts/deploy_aws.sh`
3. Database init → `scripts/seed_data.py`

---

## 📚 Related Documentation

- [README.md](README.md) - Main documentation
- [API_DOCUMENTATION.md](API_DOCUMENTATION.md) - API reference
- [DEVELOPMENT.md](DEVELOPMENT.md) - Development guide
- [PROJECT_SUMMARY.md](PROJECT_SUMMARY.md) - Executive summary

---

**Document Version:** 1.0  
**Last Updated:** 2024-01-15  
**Status:** Production Ready ✅
