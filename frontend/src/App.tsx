import { useState } from 'react'
import ResumeUpload from './components/ResumeUpload'
import ChatInterface from './components/ChatInterface'
import './App.css'

function App() {
  const [resumeId, setResumeId] = useState<string | null>(null)
  const [shareableLink, setShareableLink] = useState<string | null>(null)

  const handleUploadSuccess = (id: string) => {
    setResumeId(id)
    const baseUrl = window.location.origin
    setShareableLink(`${baseUrl}/chat/${id}`)
  }

  return (
    <div className="container">
      <div style={{ textAlign: 'center', marginBottom: '3rem' }}>
        <h1 style={{ fontSize: '3rem', marginBottom: '1rem' }}>
          Resume AI 🤖
        </h1>
        <p style={{ fontSize: '1.25rem', color: 'rgba(255, 255, 255, 0.9)' }}>
          Upload your resume and get a shareable link for recruiters to ask questions
        </p>
      </div>

      {!resumeId ? (
        <ResumeUpload onSuccess={handleUploadSuccess} />
      ) : (
        <div>
          {shareableLink && (
            <div className="card">
              <h2>✅ Resume Uploaded Successfully!</h2>
              <p style={{ marginBottom: '1rem' }}>
                Share this link with recruiters:
              </p>
              <div style={{
                display: 'flex',
                gap: '1rem',
                alignItems: 'center',
                flexWrap: 'wrap',
              }}>
                <input
                  type="text"
                  value={shareableLink}
                  readOnly
                  className="input"
                  style={{ flex: 1, minWidth: '300px' }}
                />
                <button
                  className="button"
                  onClick={() => {
                    navigator.clipboard.writeText(shareableLink)
                    alert('Link copied to clipboard!')
                  }}
                >
                  Copy Link
                </button>
              </div>
              <p style={{ marginTop: '1rem', fontSize: '0.9rem', color: '#666' }}>
                You can also test the chatbot below:
              </p>
            </div>
          )}

          <ChatInterface resumeId={resumeId} />
        </div>
      )}
    </div>
  )
}

export default App
