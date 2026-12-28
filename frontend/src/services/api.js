// Every call to the backend goes through this file.
import axios from 'axios'

const http = axios.create({
  baseURL: import.meta.env.VITE_API_URL || 'http://127.0.0.1:8000',
  timeout: 60000,
})

export const checkHealth = () => http.get('/api/health', { timeout: 4000 })

export async function uploadPdf(file, onProgress) {
  const form = new FormData() // axios sets the multipart headers itself
  form.append('file', file)
  const response = await http.post('/api/upload', form, {
    onUploadProgress: (e) => e.total && onProgress(Math.round((e.loaded / e.total) * 100)),
  })
  return response.data
}

export async function askQuestion(documentId, question) {
  const response = await http.post('/api/ask', { document_id: documentId, question })
  return response.data
}

export const clearDocument = (documentId) => http.delete(`/api/document/${documentId}`)

export function errorMessage(error) {
  if (!error.response) return 'Cannot reach the backend. Check that the server is running.'
  const detail = error.response.data?.detail
  return typeof detail === 'string' ? detail : 'Something went wrong. Please try again.'
}
