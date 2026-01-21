# How React TSX Works with FastAPI

## Overview

React (TSX) and FastAPI run as **separate servers** that communicate via HTTP REST API calls. Here's how it works:

```
┌─────────────────────────────────────────────────────────────┐
│                    DEVELOPMENT SETUP                        │
└─────────────────────────────────────────────────────────────┘

Terminal 1:                    Terminal 2:
┌──────────────┐              ┌──────────────┐
│   React      │              │   FastAPI    │
│   Frontend   │              │   Backend    │
│              │              │              │
│ Port: 5173   │              │ Port: 8000   │
│ (Vite Dev)   │              │ (Uvicorn)    │
└──────┬───────┘              └──────┬───────┘
       │                              │
       │  HTTP Requests               │
       │  (axios/fetch)               │
       └───────────► http://localhost:8000/api/...
```

## How TSX Files Run

### 1. **Development Mode** (What you'll use)

**React TSX files are compiled on-the-fly by Vite:**

```bash
cd frontend
npm run dev
```

**What happens:**
1. Vite starts a development server on port 5173
2. When you open `http://localhost:5173`, Vite:
   - Reads your `.tsx` files
   - Transpiles TypeScript → JavaScript
   - Transforms JSX → React.createElement() calls
   - Serves the compiled JavaScript to the browser
   - Hot-reloads when you save changes

**Example:**
```tsx
// Your TSX file (frontend/src/components/ResumeUpload.tsx)
const response = await axios.post('http://localhost:8000/api/upload', formData)
```

**Gets compiled to:**
```javascript
// Browser receives this JavaScript
var response = await axios.post('http://localhost:8000/api/upload', formData);
```

### 2. **Production Mode** (When deploying)

```bash
cd frontend
npm run build
```

**What happens:**
1. Vite compiles all `.tsx` files → optimized JavaScript bundles
2. Creates static HTML/CSS/JS files in `dist/` folder
3. These static files are deployed to Vercel/Netlify
4. Browser downloads and runs the JavaScript

## Communication Flow

### Example: Uploading a Resume

```
┌─────────────────────────────────────────────────────────────┐
│ 1. User clicks "Upload Resume" button in React component     │
└─────────────────────────────────────────────────────────────┘
                        │
                        ▼
┌─────────────────────────────────────────────────────────────┐
│ 2. React component (ResumeUpload.tsx) calls:               │
│    axios.post('http://localhost:8000/api/upload', formData) │
└─────────────────────────────────────────────────────────────┘
                        │
                        ▼
┌─────────────────────────────────────────────────────────────┐
│ 3. HTTP POST request sent to FastAPI backend                │
│    URL: http://localhost:8000/api/upload                    │
│    Method: POST                                             │
│    Body: FormData (file)                                     │
└─────────────────────────────────────────────────────────────┘
                        │
                        ▼
┌─────────────────────────────────────────────────────────────┐
│ 4. FastAPI receives request in main.py:                     │
│    @app.post("/api/upload")                                 │
│    async def upload_resume(file: UploadFile)                │
└─────────────────────────────────────────────────────────────┘
                        │
                        ▼
┌─────────────────────────────────────────────────────────────┐
│ 5. FastAPI processes file:                                   │
│    - Validates file type                                     │
│    - Extracts text (PDF/DOCX)                                │
│    - Chunks text for RAG                                     │
│    - Saves to file system                                    │
└─────────────────────────────────────────────────────────────┘
                        │
                        ▼
┌─────────────────────────────────────────────────────────────┐
│ 6. FastAPI returns JSON response:                           │
│    { "success": true, "resume_id": "abc123" }              │
└─────────────────────────────────────────────────────────────┘
                        │
                        ▼
┌─────────────────────────────────────────────────────────────┐
│ 7. React receives response and updates UI:                  │
│    - Shows success message                                   │
│    - Displays shareable link                                 │
│    - Shows chat interface                                    │
└─────────────────────────────────────────────────────────────┘
```

## Key Points

### 1. **Separate Servers**
- React runs on **port 5173** (frontend)
- FastAPI runs on **port 8000** (backend)
- They are **completely independent**

### 2. **HTTP Communication**
- React makes HTTP requests using `axios` or `fetch`
- FastAPI receives HTTP requests and returns JSON responses
- No direct code sharing - only API calls

### 3. **CORS Configuration**
FastAPI needs to allow requests from React:

```python
# backend/main.py
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],  # React dev server
    allow_methods=["*"],
    allow_headers=["*"],
)
```

### 4. **TypeScript in React**
- `.tsx` files are TypeScript + JSX
- Vite compiles them automatically
- Type checking happens during development
- No TypeScript in browser - it's compiled to JavaScript

## File Structure

```
frontend/
├── src/
│   ├── components/
│   │   ├── ResumeUpload.tsx    ← React component (TSX)
│   │   └── ChatInterface.tsx   ← React component (TSX)
│   ├── App.tsx                 ← Main app (TSX)
│   └── main.tsx                ← Entry point (TSX)
├── vite.config.ts              ← Vite config
└── package.json                ← Dependencies

backend/
├── main.py                     ← FastAPI app (Python)
├── guardrails.py               ← Python module
├── resume_processor.py         ← Python module
└── rag.py                      ← Python module
```

## Running Both Servers

### Option 1: Two Terminals (Recommended)

**Terminal 1 - Backend:**
```bash
cd backend
python -m venv venv
venv\Scripts\activate  # Windows
pip install -r requirements.txt
python main.py
# Backend running on http://localhost:8000
```

**Terminal 2 - Frontend:**
```bash
cd frontend
npm install
npm run dev
# Frontend running on http://localhost:5173
```

### Option 2: Use a Process Manager (Advanced)

Create `package.json` in root:
```json
{
  "scripts": {
    "dev:frontend": "cd frontend && npm run dev",
    "dev:backend": "cd backend && python main.py",
    "dev": "concurrently \"npm run dev:backend\" \"npm run dev:frontend\""
  }
}
```

## API Calls in React Components

### Example 1: Upload Resume

```tsx
// frontend/src/components/ResumeUpload.tsx
const handleUpload = async () => {
  const formData = new FormData()
  formData.append('file', file)
  
  // HTTP POST to FastAPI
  const response = await axios.post(
    'http://localhost:8000/api/upload',  // FastAPI endpoint
    formData
  )
  
  // Handle response
  if (response.data.success) {
    onSuccess(response.data.resume_id)
  }
}
```

### Example 2: Chat

```tsx
// frontend/src/components/ChatInterface.tsx
const handleSend = async () => {
  // HTTP POST to FastAPI
  const response = await axios.post(
    'http://localhost:8000/api/chat',
    {
      question: input,
      resume_id: resumeId
    }
  )
  
  // Update React state
  setMessages(prev => [...prev, {
    role: 'assistant',
    content: response.data.answer
  }])
}
```

## Production Deployment

### Frontend (React)
1. Build: `npm run build` → creates `dist/` folder
2. Deploy `dist/` to Vercel/Netlify
3. Update API URLs to production backend URL

### Backend (FastAPI)
1. Deploy to Railway/Render
2. Set environment variables
3. Update CORS to allow production frontend URL

## Troubleshooting

**Problem:** CORS errors
- **Solution:** Make sure FastAPI CORS includes your React URL

**Problem:** Can't connect to backend
- **Solution:** Check backend is running on port 8000
- **Solution:** Verify API URLs in React components

**Problem:** TypeScript errors
- **Solution:** Run `npm install` in frontend folder
- **Solution:** Check `tsconfig.json` is correct

## Summary

1. **React TSX** = Frontend (runs in browser, compiled by Vite)
2. **FastAPI** = Backend (runs on server, handles API requests)
3. **Communication** = HTTP REST API calls (axios/fetch)
4. **Development** = Two separate servers running simultaneously
5. **Production** = Frontend deployed as static files, Backend as API service

They work together but are completely separate applications!
