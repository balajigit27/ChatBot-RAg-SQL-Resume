# Development Guide

## Local Development Setup

### Prerequisites

- Python 3.11+
- pip or conda
- Docker & Docker Compose (optional, for containerized development)
- PostgreSQL (or use Docker)
- Redis (or use Docker)
- Git

### Step 1: Clone Repository

```bash
git clone <repository-url>
cd chatbotrag
```

### Step 2: Create Virtual Environment

```bash
# Using venv
python -m venv venv

# Activate (Linux/Mac)
source venv/bin/activate

# Activate (Windows)
venv\Scripts\activate
```

### Step 3: Install Dependencies

```bash
pip install -r requirements.txt
```

### Step 4: Setup Environment Variables

```bash
cp .env.example .env
```

Edit `.env` with your configuration:

```env
# Required
OPENAI_API_KEY=sk-...
DATABASE_URL=postgresql://user:password@localhost:5432/chatbot_db
SECRET_KEY=your-very-secret-key

# Optional (pick one)
PINECONE_API_KEY=...
# OR
WEAVIATE_URL=http://localhost:8080
```

### Step 5: Start Services (Docker)

```bash
docker-compose up -d
```

This starts:
- PostgreSQL on port 5432
- Redis on port 6379
- Weaviate on port 8080 (optional)

### Step 6: Initialize Database

```bash
# Create tables
python backend/app/db/init_db.py

# Optional: seed sample data
python scripts/seed_data.py
```

### Step 7: Run Development Server

```bash
cd backend
uvicorn app.main:app --reload
```

Server runs on: http://localhost:8000

API Docs: http://localhost:8000/docs

## Development Workflow

### Code Organization

```
backend/app/
├── api/              # API endpoints (FastAPI routers)
├── core/             # Configuration and security
├── db/               # Database setup
├── models/           # SQLAlchemy models
├── schemas/          # Pydantic schemas
├── services/         # Business logic
└── utils/            # Utilities
```

### Adding New Features

1. **Define Database Model** (if needed)
   ```python
   # models/feature.py
   from app.db.base import Base
   
   class Feature(Base):
       __tablename__ = "features"
       # columns...
   ```

2. **Create Pydantic Schema** (for API)
   ```python
   # schemas/feature.py
   from pydantic import BaseModel
   
   class FeatureResponse(BaseModel):
       id: int
       name: str
   ```

3. **Implement Service Logic**
   ```python
   # services/feature_service.py
   class FeatureService:
       def create_feature(self, db: Session, name: str):
           # Business logic
           pass
   ```

4. **Create API Routes**
   ```python
   # api/features.py
   from fastapi import APIRouter
   
   router = APIRouter(prefix="/api/features")
   
   @router.post("")
   async def create_feature(data: FeatureCreate):
       # Endpoint logic
       pass
   ```

5. **Include Router in Main App**
   ```python
   # main.py
   from api.features import router as features_router
   app.include_router(features_router)
   ```

### Testing

```bash
# Run all tests
pytest backend/tests/ -v

# Run specific test file
pytest backend/tests/test_auth.py -v

# Run with coverage
pytest backend/tests/ --cov=backend/app

# Run tests matching pattern
pytest backend/tests/ -k "test_login"
```

### Code Quality

```bash
# Format code (Black)
black backend/

# Check formatting
black --check backend/

# Lint (Pylint)
pylint backend/app

# Type checking (Mypy)
mypy backend/app

# All checks
make lint
```

## API Development

### Creating an Endpoint

```python
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.db import get_db
from app.schemas import MySchema
from app.services import MyService
from app.api.dependencies import get_current_user

router = APIRouter(prefix="/api/items", tags=["Items"])
service = MyService()

@router.get("/{item_id}")
async def get_item(
    item_id: int,
    current_user = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    try:
        item = service.get_item(db, item_id)
        if not item:
            raise HTTPException(status_code=404, detail="Item not found")
        return item
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
```

### Authentication

```python
from app.api.dependencies import get_current_user

@router.get("/profile")
async def get_profile(current_user = Depends(get_current_user)):
    return current_user
```

### Request Validation

```python
from pydantic import BaseModel, Field

class ItemCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=100)
    description: str = Field(None, max_length=500)
    price: float = Field(..., gt=0)
```

## LangChain Integration

### Using LLM Service

```python
from app.services import LLMService

llm_service = LLMService()

# Generate response
response = llm_service.generate_response(
    prompt="What is the capital of France?",
    system_message="You are a helpful assistant."
)
```

### Using RAG Service

```python
from app.services import VectorStoreService

vector_service = VectorStoreService()

# Search documents
results = vector_service.search(
    query="How do I reset my password?",
    top_k=5
)
```

### Using SQL Service

```python
from app.services import SQLService

sql_service = SQLService()

# Get schema
schema = sql_service.get_schema_info()

# Execute query
results = sql_service.execute_query("SELECT * FROM users", db)
```

## Database Migrations

Using Alembic for migrations:

```bash
# Create migration
alembic revision --autogenerate -m "Add new column"

# Apply migrations
alembic upgrade head

# Rollback
alembic downgrade -1
```

## Debugging

### Enable Debug Logging

```python
import logging

logging.basicConfig(level=logging.DEBUG)
```

### Using Debugger

```python
# Add breakpoint in code
breakpoint()

# Or use pdb
import pdb; pdb.set_trace()
```

### VS Code Debugger

Create `.vscode/launch.json`:

```json
{
    "version": "0.2.0",
    "configurations": [
        {
            "name": "Python: FastAPI",
            "type": "python",
            "request": "launch",
            "program": "${workspaceFolder}/backend/app/main.py",
            "console": "integratedTerminal",
            "justMyCode": true,
            "env": {
                "PYTHONPATH": "${workspaceFolder}/backend"
            }
        }
    ]
}
```

## Docker Development

### Build Image

```bash
docker build -t chatbot-api:dev .
```

### Run Container

```bash
docker run -p 8000:8000 \
  -e DATABASE_URL=postgresql://user:pass@host/db \
  -e OPENAI_API_KEY=sk-... \
  chatbot-api:dev
```

### Docker Compose

```bash
# Start all services
docker-compose up -d

# View logs
docker-compose logs -f api

# Stop services
docker-compose down
```

## Performance Profiling

### Using Locust for Load Testing

```bash
pip install locust

locust -f scripts/locustfile.py --host=http://localhost:8000
```

### Profiling Code

```python
import cProfile
import pstats

pr = cProfile.Profile()
pr.enable()

# Code to profile

pr.disable()
ps = pstats.Stats(pr)
ps.sort_stats('cumulative')
ps.print_stats(10)
```

## Troubleshooting

### Database Connection Issues

```bash
# Check PostgreSQL
psql -h localhost -U chatbot_user -d chatbot_db

# Check connection string
python -c "from app.db import engine; print(engine.url)"
```

### Import Errors

```bash
# Ensure backend is in PYTHONPATH
export PYTHONPATH="${PYTHONPATH}:$(pwd)/backend"
```

### Port Already in Use

```bash
# Find process using port
lsof -i :8000

# Kill process
kill -9 <PID>
```

## Next Steps

- [ ] Implement feature branches
- [ ] Set up CI/CD pipeline
- [ ] Add more comprehensive tests
- [ ] Performance optimization
- [ ] Security hardening
- [ ] Documentation updates

## Resources

- [FastAPI Documentation](https://fastapi.tiangolo.com/)
- [SQLAlchemy Documentation](https://docs.sqlalchemy.org/)
- [LangChain Documentation](https://python.langchain.com/)
- [OpenAI API Reference](https://platform.openai.com/docs/api-reference)

---

Happy coding! 🚀
