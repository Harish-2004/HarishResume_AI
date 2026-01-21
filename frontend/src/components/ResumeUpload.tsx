import { useState } from 'react'
import axios from 'axios'
import { API_ENDPOINTS } from '../config'

interface ResumeUploadProps {
  onSuccess: (resumeId: string) => void
}

export default function ResumeUpload({ onSuccess }: ResumeUploadProps) {
  const [file, setFile] = useState<File | null>(null)
  const [uploading, setUploading] = useState(false)
  const [error, setError] = useState<string | null>(null)

  const handleFileChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    if (e.target.files && e.target.files[0]) {
      setFile(e.target.files[0])
      setError(null)
    }
  }

  const handleUpload = async () => {
    if (!file) {
      setError('Please select a file')
      return
    }

    setUploading(true)
    setError(null)

    try {
      const formData = new FormData()
      formData.append('file', file)

      const response = await axios.post(API_ENDPOINTS.UPLOAD, formData, {
        headers: {
          'Content-Type': 'multipart/form-data',
        },
      })

      if (response.data.success) {
        onSuccess(response.data.resume_id)
      } else {
        setError(response.data.error || 'Upload failed')
      }
    } catch (err: any) {
      setError(err.response?.data?.error || 'Failed to upload resume')
    } finally {
      setUploading(false)
    }
  }

  return (
    <div className="card">
      <h2>Upload Your Resume</h2>
      <p style={{ marginBottom: '1rem' }}>
        Supported formats: PDF, DOCX, TXT (Max 5MB)
      </p>

      {error && <div className="error">{error}</div>}

      <input
        type="file"
        accept=".pdf,.docx,.txt"
        onChange={handleFileChange}
        disabled={uploading}
        style={{ marginBottom: '1rem' }}
      />

      <button
        className="button"
        onClick={handleUpload}
        disabled={!file || uploading}
      >
        {uploading ? (
          <>
            <span className="loading" style={{ marginRight: '0.5rem' }}></span>
            Uploading...
          </>
        ) : (
          'Upload Resume'
        )}
      </button>
    </div>
  )
}
