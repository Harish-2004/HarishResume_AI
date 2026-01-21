# Quick Setup Guide

## Step-by-Step Setup

### 1. Backend Setup (Python FastAPI)

```bash
# Navigate to backend
cd backend

# Create virtual environment
python -m venv venv

# Activate virtual environment
# Windows:
venv\Scripts\activate
# Mac/Linux:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Create .env file
cp .env.example .env

# Edit .env and add your API keys:
# OPENAI_API_KEY=your_key_here
# GROQ_API_KEY=your_key_here

# Run backend
python main.py
```

Backend will run on: `http://localhost:8000`

### 2. Frontend Setup (React)

Open a **new terminal**:

```bash
# Navigate to frontend
cd frontend

# Install dependencies
npm install

# Run frontend
npm run dev
```

Frontend will run on: `http://localhost:5173`

### 3. Get API Keys

**Groq API (Free):**
1. Go to https://console.groq.com
2. Sign up (free tier available)
3. Create API key
4. Add to `backend/.env` as `GROQ_API_KEY`

**OpenAI API (Pay-as-you-go, very cheap for embeddings):**
1. Go to https://platform.openai.com
2. Sign up
3. Add credits ($5 minimum)
4. Create API key
5. Add to `backend/.env` as `OPENAI_API_KEY`

### 4. Test the Application

1. Open `http://localhost:5173` in your browser
2. Upload a resume (PDF, DOCX, or TXT)
3. Get your shareable link
4. Test asking questions about the resume

## Troubleshooting

**Backend won't start:**
- Make sure virtual environment is activated
- Check that all dependencies are installed: `pip install -r requirements.txt`
- Verify `.env` file exists with API keys

**Frontend won't start:**
- Make sure you're in the `frontend` directory
- Run `npm install` first
- Check Node.js version (need 18+)

**CORS errors:**
- Make sure backend is running on port 8000
- Check that frontend is using the correct API URL in components

**API errors:**
- Verify API keys are correct in `backend/.env`
- Check that you have credits/quota available
