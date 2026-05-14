# API Documentation

## Base URL

```
http://localhost:8000/api
```

## Authentication

All endpoints except `/auth/register` and `/auth/login` require a Bearer token in the Authorization header:

```
Authorization: Bearer <access_token>
```

## Authentication Endpoints

### Register User

**Endpoint:** `POST /auth/register`

**Request Body:**
```json
{
  "username": "johndoe",
  "email": "john@example.com",
  "full_name": "John Doe",
  "password": "SecurePassword123!"
}
```

**Response:** `201 Created`
```json
{
  "id": 1,
  "username": "johndoe",
  "email": "john@example.com",
  "full_name": "John Doe",
  "is_active": true,
  "is_superuser": false,
  "created_at": "2024-01-15T10:30:00Z",
  "updated_at": "2024-01-15T10:30:00Z",
  "last_login": null
}
```

---

### Login

**Endpoint:** `POST /auth/login`

**Request Body:**
```json
{
  "username": "johndoe",
  "password": "SecurePassword123!"
}
```

**Response:** `200 OK`
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "refresh_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "bearer",
  "expires_in": 3600
}
```

---

### Refresh Token

**Endpoint:** `POST /auth/refresh`

**Request Body:**
```json
{
  "refresh_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9..."
}
```

**Response:** `200 OK`
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "bearer",
  "expires_in": 3600
}
```

---

## Conversation Endpoints

### Create Conversation

**Endpoint:** `POST /conversations`

**Request Body:**
```json
{
  "title": "Project Discussion",
  "description": "Discussing Q1 roadmap"
}
```

**Response:** `201 Created`
```json
{
  "id": 1,
  "user_id": 1,
  "title": "Project Discussion",
  "description": "Discussing Q1 roadmap",
  "created_at": "2024-01-15T10:30:00Z",
  "updated_at": "2024-01-15T10:30:00Z"
}
```

---

### List Conversations

**Endpoint:** `GET /conversations?skip=0&limit=20`

**Query Parameters:**
- `skip` (int): Number of items to skip (default: 0)
- `limit` (int): Maximum items to return (default: 20)

**Response:** `200 OK`
```json
[
  {
    "id": 1,
    "user_id": 1,
    "title": "Project Discussion",
    "description": "Discussing Q1 roadmap",
    "created_at": "2024-01-15T10:30:00Z",
    "updated_at": "2024-01-15T10:30:00Z"
  }
]
```

---

### Get Conversation with History

**Endpoint:** `GET /conversations/{conversation_id}`

**Response:** `200 OK`
```json
{
  "id": 1,
  "user_id": 1,
  "title": "Project Discussion",
  "description": "Discussing Q1 roadmap",
  "created_at": "2024-01-15T10:30:00Z",
  "updated_at": "2024-01-15T10:30:00Z",
  "messages": [
    {
      "id": 1,
      "conversation_id": 1,
      "role": "user",
      "content": "What's the project timeline?",
      "metadata": null,
      "created_at": "2024-01-15T10:31:00Z"
    },
    {
      "id": 2,
      "conversation_id": 1,
      "role": "assistant",
      "content": "The project timeline spans Q1 and Q2...",
      "metadata": {
        "sources_count": 2
      },
      "created_at": "2024-01-15T10:31:05Z"
    }
  ]
}
```

---

### Send Message

**Endpoint:** `POST /conversations/{conversation_id}/chat`

**Request Body:**
```json
{
  "message": "Tell me about our API architecture",
  "knowledge_base_id": 1,
  "use_rag": true,
  "use_sql": false,
  "include_sources": true
}
```

**Request Parameters:**
- `message` (string, required): The user message
- `knowledge_base_id` (integer): ID of knowledge base to search
- `use_rag` (boolean): Enable RAG search (default: true)
- `use_sql` (boolean): Enable SQL query generation (default: false)
- `include_sources` (boolean): Include source documents in response

**Response:** `200 OK`
```json
{
  "conversation_id": 1,
  "message_id": 3,
  "response": "Based on the system architecture documentation, our API uses FastAPI with...",
  "sources": [
    {
      "content": "The LLM Chatbot Platform is built on a microservices-ready architecture...",
      "relevance": 0.92
    }
  ],
  "execution_time": 2.34,
  "tokens_used": {
    "prompt_tokens": 150,
    "completion_tokens": 200,
    "total_tokens": 350
  }
}
```

---

### Delete Conversation

**Endpoint:** `DELETE /conversations/{conversation_id}`

**Response:** `204 No Content`

---

## Knowledge Base Endpoints

### Create Knowledge Base

**Endpoint:** `POST /knowledge-bases`

**Request Body:**
```json
{
  "name": "Company Policies",
  "description": "All company policies and procedures",
  "is_public": false
}
```

**Response:** `201 Created`
```json
{
  "id": 1,
  "creator_id": 1,
  "name": "Company Policies",
  "description": "All company policies and procedures",
  "is_public": false,
  "created_at": "2024-01-15T10:30:00Z",
  "updated_at": "2024-01-15T10:30:00Z"
}
```

---

### Get Knowledge Base with Documents

**Endpoint:** `GET /knowledge-bases/{kb_id}`

**Response:** `200 OK`
```json
{
  "id": 1,
  "creator_id": 1,
  "name": "Company Policies",
  "description": "All company policies and procedures",
  "is_public": false,
  "created_at": "2024-01-15T10:30:00Z",
  "updated_at": "2024-01-15T10:30:00Z",
  "documents": [
    {
      "id": 1,
      "knowledge_base_id": 1,
      "filename": "data_privacy_policy.pdf",
      "file_type": ".pdf",
      "file_size": 245632,
      "is_processed": true,
      "processing_error": null,
      "created_at": "2024-01-15T10:31:00Z",
      "updated_at": "2024-01-15T10:31:30Z"
    }
  ]
}
```

---

### Upload Document

**Endpoint:** `POST /knowledge-bases/{kb_id}/documents`

**Request:**
- Method: `POST`
- Content-Type: `multipart/form-data`
- Form field: `file` (binary file)

**Supported File Types:**
- `.pdf` - PDF documents
- `.docx` - Word documents
- `.txt` - Text files
- `.xlsx` - Excel spreadsheets
- `.pptx` - PowerPoint presentations

**Response:** `200 OK`
```json
{
  "id": 1,
  "filename": "company_policies.pdf",
  "file_size": 245632,
  "is_processing": true,
  "message": "Document uploaded and queued for processing"
}
```

---

### Delete Document

**Endpoint:** `DELETE /knowledge-bases/{kb_id}/documents/{doc_id}`

**Response:** `204 No Content`

---

## Error Responses

### 400 Bad Request
```json
{
  "detail": "Invalid request data"
}
```

### 401 Unauthorized
```json
{
  "detail": "Invalid or expired token"
}
```

### 403 Forbidden
```json
{
  "detail": "Access denied"
}
```

### 404 Not Found
```json
{
  "detail": "Resource not found"
}
```

### 500 Internal Server Error
```json
{
  "detail": "Internal server error"
}
```

---

## Rate Limiting

All API endpoints are rate-limited to **100 requests per 60 seconds** per user.

Response Headers:
- `X-RateLimit-Limit`: 100
- `X-RateLimit-Remaining`: 95
- `X-RateLimit-Reset`: 1705326660

When limit is exceeded: `429 Too Many Requests`

---

## Examples

### Complete Chat Flow

```bash
# 1. Register user
curl -X POST http://localhost:8000/api/auth/register \
  -H "Content-Type: application/json" \
  -d '{
    "username": "demo",
    "email": "demo@example.com",
    "password": "DemoPass123!"
  }'

# 2. Login
curl -X POST http://localhost:8000/api/auth/login \
  -H "Content-Type: application/json" \
  -d '{
    "username": "demo",
    "password": "DemoPass123!"
  }'
# Returns: {"access_token": "...", ...}

# 3. Create knowledge base
curl -X POST http://localhost:8000/api/knowledge-bases \
  -H "Authorization: Bearer <token>" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "My Docs",
    "description": "My documentation"
  }'
# Returns: {"id": 1, ...}

# 4. Upload document
curl -X POST http://localhost:8000/api/knowledge-bases/1/documents \
  -H "Authorization: Bearer <token>" \
  -F "file=@mydoc.pdf"

# 5. Create conversation
curl -X POST http://localhost:8000/api/conversations \
  -H "Authorization: Bearer <token>" \
  -H "Content-Type: application/json" \
  -d '{
    "title": "Chat about my docs"
  }'
# Returns: {"id": 1, ...}

# 6. Send message
curl -X POST http://localhost:8000/api/conversations/1/chat \
  -H "Authorization: Bearer <token>" \
  -H "Content-Type: application/json" \
  -d '{
    "message": "What does the document say?",
    "knowledge_base_id": 1,
    "use_rag": true
  }'
```

---

## Webhook Events (Future)

The platform will support webhooks for:
- `conversation.created`
- `message.sent`
- `document.processed`
- `error.occurred`

---

## SDKs

Official SDKs available for:
- Python: `pip install chatbot-sdk`
- JavaScript: `npm install @chatbot/sdk`
- Go: `go get github.com/chatbot/go-sdk`

---

For more information, visit the [API Documentation Portal](https://api-docs.example.com)
