"""
Resume Processor - Handles PDF/DOCX parsing and text extraction
"""

import os
import json
import uuid
from datetime import datetime
from typing import Dict, List, Optional
import PyPDF2
from docx import Document
import io


class ResumeProcessor:
    """Process and manage resume files"""
    
    def __init__(self, resumes_dir: str = "resumes"):
        self.resumes_dir = resumes_dir
        self._ensure_dir()
    
    def _ensure_dir(self):
        """Ensure resumes directory exists"""
        os.makedirs(self.resumes_dir, exist_ok=True)
    
    async def process_resume(self, file_contents: bytes, filename: str) -> Dict:
        """
        Process uploaded resume file
        
        Args:
            file_contents: File contents as bytes
            filename: Original filename
        
        Returns:
            Dict with resume data including id, text, chunks, uploaded_at
        """
        # Generate unique resume ID
        resume_id = str(uuid.uuid4())
        
        # Extract text based on file type
        text = self._extract_text(file_contents, filename)
        
        # Clean and chunk the text
        cleaned_text = self._clean_text(text)
        chunks = self._chunk_text(cleaned_text)
        
        resume_data = {
            'id': resume_id,
            'text': cleaned_text,
            'chunks': chunks,
            'uploaded_at': datetime.now().isoformat(),
        }
        
        # Save resume data
        await self.save_resume(resume_id, resume_data)
        
        return resume_data
    
    def _extract_text(self, file_contents: bytes, filename: str) -> str:
        """Extract text from file based on type"""
        if filename.endswith('.pdf'):
            return self._extract_from_pdf(file_contents)
        elif filename.endswith('.docx'):
            return self._extract_from_docx(file_contents)
        elif filename.endswith('.txt'):
            return file_contents.decode('utf-8')
        else:
            raise ValueError('Unsupported file type. Please upload PDF, DOCX, or TXT.')
    
    def _extract_from_pdf(self, file_contents: bytes) -> str:
        """Extract text from PDF"""
        try:
            pdf_file = io.BytesIO(file_contents)
            pdf_reader = PyPDF2.PdfReader(pdf_file)
            text = ''
            for page in pdf_reader.pages:
                text += page.extract_text() + '\n'
            return text
        except Exception as e:
            raise ValueError(f'Failed to extract text from PDF: {str(e)}')
    
    def _extract_from_docx(self, file_contents: bytes) -> str:
        """Extract text from DOCX"""
        try:
            doc_file = io.BytesIO(file_contents)
            doc = Document(doc_file)
            text = '\n'.join([paragraph.text for paragraph in doc.paragraphs])
            return text
        except Exception as e:
            raise ValueError(f'Failed to extract text from DOCX: {str(e)}')
    
    def _clean_text(self, text: str) -> str:
        """Clean extracted text"""
        import re
        # Replace multiple spaces with single space
        text = re.sub(r'\s+', ' ', text)
        # Replace multiple newlines with double newline
        text = re.sub(r'\n{3,}', '\n\n', text)
        return text.strip()
    
    def _chunk_text(self, text: str, chunk_size: int = 500, overlap: int = 50) -> List[str]:
        """Chunk text into smaller pieces for RAG"""
        import re
        
        chunks = []
        sentences = re.split(r'[.!?]\s+', text)
        
        current_chunk = ''
        
        for sentence in sentences:
            if len(current_chunk + sentence) > chunk_size and current_chunk:
                chunks.append(current_chunk.strip())
                # Overlap: keep last part of current chunk
                words = current_chunk.split()
                overlap_words = words[-max(1, overlap // 10):]
                current_chunk = ' '.join(overlap_words) + '. ' + sentence
            else:
                current_chunk += ('. ' if current_chunk else '') + sentence
        
        if current_chunk.strip():
            chunks.append(current_chunk.strip())
        
        # Filter out very short chunks
        return [chunk for chunk in chunks if len(chunk) > 50]
    
    async def save_resume(self, resume_id: str, data: Dict):
        """Save resume data to file"""
        file_path = os.path.join(self.resumes_dir, f'{resume_id}.json')
        with open(file_path, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
    
    async def load_resume(self, resume_id: str) -> Optional[Dict]:
        """Load resume data"""
        try:
            file_path = os.path.join(self.resumes_dir, f'{resume_id}.json')
            with open(file_path, 'r', encoding='utf-8') as f:
                return json.load(f)
        except FileNotFoundError:
            return None
        except Exception as e:
            print(f"Error loading resume: {e}")
            return None
    
    async def delete_resume(self, resume_id: str):
        """Delete resume data"""
        try:
            file_path = os.path.join(self.resumes_dir, f'{resume_id}.json')
            if os.path.exists(file_path):
                os.remove(file_path)
        except Exception as e:
            print(f"Error deleting resume: {e}")
