# Resume AI - Shareable Resume Chatbot

A free, deployable Resume AI chatbot built with **React** (frontend) and **Python FastAPI** (backend). It answers questions based solely on your uploaded resume, with AWS-style guardrails for content filtering, prompt injection protection, and PII detection.

## Features

- 🤖 **RAG-based Q&A**: Answers questions only from your uploaded resume
- 🛡️ **Guardrails**: Content filtering, prompt injection protection, PII detection (similar to AWS Bedrock Guardrails)
- 🔗 **Shareable Links**: Generate unique links to share with recruiters
- 🚀 **Free Deployment**: Deploy frontend on Vercel/Netlify, backend on Railway/Render (free tiers)
- 💰 **Free AI**: Uses Groq API (generous free tier) + OpenAI embeddings

## Tech Stack

- **Frontend**: React + TypeScript + Vite
- **Backend**: Python FastAPI
- **AI**: Groq API (Llama models) + OpenAI embeddings
- **RAG**: Vector embeddings + cosine similarity search
- **Storage**: File system (can upgrade to cloud storage)

## Project Structure

```
Resume_AI/
├── frontend/          # React frontend
│   ├── src/
│   │   ├── components/
│   │   ├── App.tsx
│   │   └── main.tsx
│   └── package.json
├── backend/           # Python FastAPI backend
│   ├── main.py
│   ├── guardrails.py
│   ├── resume_processor.py
│   ├── rag.py
│   └── requirements.txt
└── README.md
```

## Setup Instructions

### Prerequisites

- Node.js 18+ and npm
- Python 3.9+
- API Keys:
  - **Groq API**: Sign up at https://console.groq.com (free tier available)
  - **OpenAI API**: Sign up at https://platform.openai.com (for embeddings, pay-as-you-go)

### Backend Setup

1. **Navigate to backend directory**:
```bash
cd backend
```

2. **Create virtual environment**:
```bash
python -m venv venv

# Windows
venv\Scripts\activate

# Mac/Linux
source venv/bin/activate
```

3. **Install dependencies**:
```bash
pip install -r requirements.txt
```

4. **Set up environment variables**:
```bash
# Copy .env.example to .env
cp .env.example .env

# Edit .env and add your API keys
```

5. **Run the backend server**:
```bash
python main.py
```

The backend will run on `http://localhost:8000`

### Frontend Setup

1. **Navigate to frontend directory** (in a new terminal)**:
```bash
cd frontend
```

2. **Install dependencies**:
```bash
npm install
```

3. **Run the development server**:
```bash
npm run dev
```

The frontend will run on `http://localhost:5173` (or `http://localhost:3000`)

## Usage

1. **Upload your resume** (PDF, DOCX, or TXT format)
2. **Get a shareable link** - Copy the generated link
3. **Share with recruiters** - They can ask questions about your resume
4. **Test the chatbot** - Try asking questions like:
   - "What are the candidate's skills?"
   - "Tell me about their work experience"
   - "What is their educational background?"

## Guardrails

The system includes AWS-style guardrails:

- **Content Filtering**: Blocks inappropriate content
- **Prompt Injection Protection**: Prevents jailbreak attempts and system prompt manipulation
- **PII Detection**: Detects and handles sensitive information (email, phone, SSN, credit card)
- **Off-Topic Filtering**: Ensures questions are resume-related
- **Resume-Only Answers**: Ensures responses come from uploaded resume only

## Deployment

### Frontend (Vercel - Free)

1. Install Vercel CLI: `npm i -g vercel`
2. In `frontend/` directory: `vercel`
3. Update API URL in `frontend/src/components/*.tsx` to your backend URL

### Backend (Railway/Render - Free)

**Railway:**
1. Sign up at https://railway.app
2. Create new project, connect GitHub repo
3. Add environment variables (OPENAI_API_KEY, GROQ_API_KEY)
4. Deploy!

**Render:**
1. Sign up at https://render.com
2. Create new Web Service
3. Connect GitHub repo, set root directory to `backend/`
4. Add environment variables
5. Deploy!

### Update Frontend API URLs

After deploying backend, update API URLs in:
- `frontend/src/components/ResumeUpload.tsx`
- `frontend/src/components/ChatInterface.tsx`

Change `http://localhost:8000` to your deployed backend URL.

## API Endpoints

- `POST /api/upload` - Upload resume file
- `POST /api/chat` - Ask questions about resume
- `GET /api/resume/{resume_id}` - Get resume metadata
- `DELETE /api/resume/{resume_id}` - Delete resume

## License

MIT

## Support

For issues or questions, please open an issue on GitHub.
