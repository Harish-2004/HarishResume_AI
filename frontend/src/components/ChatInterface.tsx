import { useState, useRef, useEffect } from 'react'
import axios from 'axios'
import { API_ENDPOINTS } from '../config'

interface Message {
  role: 'user' | 'assistant'
  content: string
}

interface ChatInterfaceProps {
  resumeId: string
}

export default function ChatInterface({ resumeId }: ChatInterfaceProps) {
  const [messages, setMessages] = useState<Message[]>([])
  const [input, setInput] = useState('')
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState<string | null>(null)
  const messagesEndRef = useRef<HTMLDivElement>(null)

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' })
  }

  useEffect(() => {
    scrollToBottom()
  }, [messages])

  const handleSend = async () => {
    if (!input.trim() || loading) return

    const userMessage: Message = { role: 'user', content: input }
    setMessages(prev => [...prev, userMessage])
    setInput('')
    setLoading(true)
    setError(null)

    try {
      const response = await axios.post(API_ENDPOINTS.CHAT, {
        question: input,
        resume_id: resumeId,
      })

      if (response.data.success) {
        const assistantMessage: Message = {
          role: 'assistant',
          content: response.data.answer,
        }
        setMessages(prev => [...prev, assistantMessage])
      } else {
        setError(response.data.error || 'Failed to get answer')
      }
    } catch (err: any) {
      setError(err.response?.data?.error || 'Failed to send message')
    } finally {
      setLoading(false)
    }
  }

  const handleKeyPress = (e: React.KeyboardEvent) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault()
      handleSend()
    }
  }

  return (
    <div className="card">
      <h2>Ask Questions About the Resume</h2>

      {error && <div className="error">{error}</div>}

      <div style={{
        maxHeight: '500px',
        overflowY: 'auto',
        marginBottom: '1rem',
        padding: '1rem',
        background: '#f9f9f9',
        borderRadius: '8px',
      }}>
        {messages.length === 0 ? (
          <p style={{ color: '#666', textAlign: 'center', padding: '2rem' }}>
            Start asking questions about the resume. Try: "What are the candidate's skills?" or "Tell me about their work experience."
          </p>
        ) : (
          messages.map((msg, idx) => (
            <div key={idx} className={`chat-message ${msg.role}`}>
              <strong>{msg.role === 'user' ? 'You' : 'AI'}:</strong>
              <p style={{ marginTop: '0.5rem', whiteSpace: 'pre-wrap' }}>{msg.content}</p>
            </div>
          ))
        )}
        {loading && (
          <div className="chat-message assistant">
            <strong>AI:</strong>
            <p style={{ marginTop: '0.5rem' }}>
              <span className="loading" style={{ marginRight: '0.5rem' }}></span>
              Thinking...
            </p>
          </div>
        )}
        <div ref={messagesEndRef} />
      </div>

      <div style={{ display: 'flex', gap: '1rem' }}>
        <textarea
          className="textarea"
          value={input}
          onChange={(e) => setInput(e.target.value)}
          onKeyPress={handleKeyPress}
          placeholder="Ask a question about the resume..."
          disabled={loading}
          style={{ flex: 1 }}
        />
        <button
          className="button"
          onClick={handleSend}
          disabled={!input.trim() || loading}
          style={{ alignSelf: 'flex-end' }}
        >
          Send
        </button>
      </div>
    </div>
  )
}
