import { useState, useEffect } from 'react'
import { useParams } from 'react-router-dom'
import axios from 'axios'
import ChatInterface from '../components/ChatInterface'
import { API_ENDPOINTS } from '../config'

export default function ChatPage() {
  const { id } = useParams<{ id: string }>()
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)

  useEffect(() => {
    const checkResume = async () => {
      if (!id) {
        setError('Invalid resume ID')
        setLoading(false)
        return
      }

      try {
        const response = await axios.get(API_ENDPOINTS.RESUME(id))
        if (response.status !== 200) {
          setError('Resume not found')
        }
      } catch (err: any) {
        setError(err.response?.status === 404 ? 'Resume not found' : 'Failed to load resume')
      } finally {
        setLoading(false)
      }
    }

    checkResume()
  }, [id])

  if (loading) {
    return (
      <div className="container">
        <div style={{ textAlign: 'center', padding: '3rem' }}>
          <div className="loading" style={{ margin: '0 auto' }}></div>
          <p style={{ marginTop: '1rem', color: 'white' }}>Loading...</p>
        </div>
      </div>
    )
  }

  if (error || !id) {
    return (
      <div className="container">
        <div className="card">
          <div className="error">
            <h2>Error</h2>
            <p>{error || 'Invalid resume ID'}</p>
          </div>
        </div>
      </div>
    )
  }

  return (
    <div className="container">
      <div style={{ textAlign: 'center', marginBottom: '3rem' }}>
        <h1 style={{ fontSize: '3rem', marginBottom: '1rem' }}>
          Resume Q&A 🤖
        </h1>
        <p style={{ fontSize: '1.25rem', color: 'rgba(255, 255, 255, 0.9)' }}>
          Ask questions about this resume
        </p>
      </div>

      <ChatInterface resumeId={id} />
    </div>
  )
}
