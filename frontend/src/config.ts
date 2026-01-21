// API Configuration
// Uses environment variable or defaults to localhost for development
export const API_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000'

export const API_ENDPOINTS = {
  UPLOAD: `${API_URL}/api/upload`,
  CHAT: `${API_URL}/api/chat`,
  RESUME: (id: string) => `${API_URL}/api/resume/${id}`,
}
