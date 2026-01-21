from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pydantic import BaseModel
from typing import Optional, List
import uvicorn
import os
from dotenv import load_dotenv

from guardrails import Guardrails
from resume_processor import ResumeProcessor
from rag import RAGSystem

load_dotenv()

app = FastAPI(title="Resume AI API", version="1.0.0")

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://localhost:5173"],  # React dev servers
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize processors
resume_processor = ResumeProcessor()
rag_system = RAGSystem()


class ChatRequest(BaseModel):
    question: str
    resume_id: str


class ChatResponse(BaseModel):
    success: bool
    answer: str
    sources: List[str]
    confidence: float
    error: Optional[str] = None


@app.get("/")
async def root():
    return {"message": "Resume AI API is running"}


@app.post("/api/upload")
async def upload_resume(file: UploadFile = File(...)):
    """Upload and process a resume file"""
    try:
        # Validate file type
        allowed_types = ["application/pdf", "application/vnd.openxmlformats-officedocument.wordprocessingml.document", "text/plain"]
        if file.content_type not in allowed_types and not file.filename.endswith(('.pdf', '.docx', '.txt')):
            raise HTTPException(status_code=400, detail="Invalid file type. Please upload PDF, DOCX, or TXT.")
        
        # Validate file size (5MB max)
        contents = await file.read()
        if len(contents) > 5 * 1024 * 1024:
            raise HTTPException(status_code=400, detail="File size exceeds 5MB limit.")
        
        # Process resume
        resume_data = await resume_processor.process_resume(contents, file.filename)
        
        return {
            "success": True,
            "resume_id": resume_data["id"],
            "message": "Resume uploaded successfully"
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/chat", response_model=ChatResponse)
async def chat(request: ChatRequest):
    """Chat endpoint - ask questions about a resume"""
    try:
        # Load resume data
        resume_data = await resume_processor.load_resume(request.resume_id)
        
        if not resume_data:
            raise HTTPException(status_code=404, detail="Resume not found")
        
        # Generate answer using RAG
        result = await rag_system.generate_answer(request.question, resume_data)
        
        return ChatResponse(
            success=True,
            answer=result["answer"],
            sources=result["sources"],
            confidence=result["confidence"]
        )
    except HTTPException:
        raise
    except Exception as e:
        return ChatResponse(
            success=False,
            answer="",
            sources=[],
            confidence=0.0,
            error=str(e)
        )


@app.get("/api/resume/{resume_id}")
async def get_resume(resume_id: str):
    """Get resume metadata"""
    try:
        resume_data = await resume_processor.load_resume(resume_id)
        
        if not resume_data:
            raise HTTPException(status_code=404, detail="Resume not found")
        
        return {
            "id": resume_data["id"],
            "uploaded_at": resume_data["uploaded_at"],
            "chunk_count": len(resume_data["chunks"])
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.delete("/api/resume/{resume_id}")
async def delete_resume(resume_id: str):
    """Delete a resume"""
    try:
        await resume_processor.delete_resume(resume_id)
        return {"success": True, "message": "Resume deleted successfully"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)
