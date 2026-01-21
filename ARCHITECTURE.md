# Architecture Overview

## System Architecture

```
┌─────────────────┐         HTTP/REST API         ┌─────────────────┐
│                 │◄─────────────────────────────►│                 │
│  React Frontend │                                │  Python FastAPI │
│  (Port 5173)    │                                │  (Port 8000)    │
│                 │                                │                 │
└─────────────────┘                                └─────────────────┘
                                                           │
                                                           │
                    ┌──────────────────────────────────────┼──────────────┐
                    │                                      │              │
                    ▼                                      ▼              ▼
            ┌──────────────┐                    ┌──────────────┐  ┌──────────────┐
            │  Guardrails  │                    │ Resume       │  │   RAG        │
            │  System      │                    │ Processor    │  │   System     │
            └──────────────┘                    └──────────────┘  └──────────────┘
                    │                                      │              │
                    │                                      │              │
                    ▼                                      ▼              ▼
            Content Filtering                    PDF/DOCX Parsing   OpenAI Embeddings
            Prompt Injection                     Text Chunking      Groq LLM
            PII Detection                         File Storage       Vector Search
```

## Component Details

### Frontend (React + TypeScript)

**Location**: `frontend/`

**Components**:
- `App.tsx` - Main app component with upload flow
- `ResumeUpload.tsx` - File upload component
- `ChatInterface.tsx` - Chat UI for Q&A
- `ChatPage.tsx` - Shareable link page

**Key Features**:
- File upload with drag & drop support
- Real-time chat interface
- Shareable link generation
- Responsive design

### Backend (Python FastAPI)

**Location**: `backend/`

**Modules**:

1. **`main.py`** - FastAPI application
   - API endpoints
   - CORS configuration
   - Request/response handling

2. **`guardrails.py`** - Safety & Content Filtering
   - Prompt injection detection
   - Content filtering
   - PII detection
   - Off-topic question filtering

3. **`resume_processor.py`** - Resume Processing
   - PDF/DOCX parsing
   - Text extraction
   - Text chunking for RAG
   - File storage management

4. **`rag.py`** - RAG System
   - Embedding generation (OpenAI)
   - Vector similarity search
   - Answer generation (Groq)
   - Context retrieval

## Data Flow

### 1. Resume Upload Flow

```
User → Frontend → POST /api/upload → Backend
                                    ↓
                            ResumeProcessor
                                    ↓
                            Extract Text → Chunk Text
                                    ↓
                            Save to File System
                                    ↓
                            Return resume_id
                                    ↓
Frontend ← Generate Shareable Link ← Backend
```

### 2. Chat Flow

```
User Question → Frontend → POST /api/chat → Backend
                                        ↓
                                Guardrails Check
                                        ↓
                                Load Resume Data
                                        ↓
                                RAG System
                                        ↓
                    ┌───────────────────┴───────────────────┐
                    │                                       │
            Generate Embeddings                    Retrieve Relevant Chunks
            (OpenAI)                              (Cosine Similarity)
                    │                                       │
                    └───────────────────┬───────────────────┘
                                        ↓
                                Generate Answer (Groq)
                                        ↓
                                Sanitize Response
                                        ↓
Frontend ← Return Answer + Sources ← Backend
```

## Guardrails Implementation

Similar to AWS Bedrock Guardrails:

1. **Content Filtering**
   - Blocks inappropriate keywords
   - Pattern matching for harmful content

2. **Prompt Injection Protection**
   - Detects jailbreak attempts
   - Blocks system prompt manipulation
   - Filters suspicious patterns

3. **PII Detection**
   - Email addresses
   - Phone numbers
   - SSN
   - Credit card numbers

4. **Off-Topic Filtering**
   - Ensures questions are resume-related
   - Blocks general knowledge questions

## RAG Implementation

**Retrieval-Augmented Generation** ensures answers come only from the resume:

1. **Embedding Generation**
   - Uses OpenAI `text-embedding-3-small` model
   - Generates embeddings for resume chunks
   - Generates embedding for user query

2. **Similarity Search**
   - Cosine similarity between query and chunks
   - Retrieves top 3 most relevant chunks
   - Minimum similarity threshold: 0.3

3. **Answer Generation**
   - Uses Groq `llama-3.1-8b-instant` model
   - Provides only resume context
   - System prompt enforces resume-only answers

## API Endpoints

### `POST /api/upload`
- Upload resume file (PDF, DOCX, TXT)
- Returns: `{ success, resume_id, message }`

### `POST /api/chat`
- Ask questions about resume
- Body: `{ question, resume_id }`
- Returns: `{ success, answer, sources, confidence }`

### `GET /api/resume/{resume_id}`
- Get resume metadata
- Returns: `{ id, uploaded_at, chunk_count }`

### `DELETE /api/resume/{resume_id}`
- Delete resume
- Returns: `{ success, message }`

## Security Considerations

1. **Input Validation**
   - File type validation
   - File size limits (5MB)
   - Content filtering via guardrails

2. **CORS Configuration**
   - Only allows specific origins
   - Configured for development and production

3. **PII Protection**
   - Detects sensitive information
   - Can be extended to redact PII from responses

4. **Rate Limiting** (To be added)
   - Can add rate limiting middleware
   - Prevents abuse

## Deployment Architecture

### Development
- Frontend: Vite dev server (port 5173)
- Backend: Uvicorn (port 8000)
- Storage: Local file system

### Production
- Frontend: Vercel/Netlify (static hosting)
- Backend: Railway/Render (Python hosting)
- Storage: Can upgrade to cloud storage (S3, etc.)

## Environment Variables

**Backend** (`backend/.env`):
- `OPENAI_API_KEY` - For embeddings
- `GROQ_API_KEY` - For LLM responses

**Frontend** (can add `.env`):
- `VITE_API_URL` - Backend API URL (for production)

## Future Enhancements

1. **Vector Database**
   - Replace file-based storage with Pinecone/Weaviate
   - Better scalability

2. **Authentication**
   - User accounts
   - Resume ownership
   - Access control

3. **Analytics**
   - Track questions asked
   - Popular resume sections
   - Usage statistics

4. **Enhanced Guardrails**
   - ML-based content classification
   - More sophisticated PII detection
   - Custom topic filtering

5. **Multi-language Support**
   - Support for resumes in different languages
   - Translation capabilities
