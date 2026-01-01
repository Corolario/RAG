import axios from 'axios'

const API_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000'

const client = axios.create({
  baseURL: API_URL,
  timeout: 120000, // 2 minutes for long operations
  headers: {
    'Content-Type': 'application/json',
  },
})

// Documents API
export const documentsApi = {
  upload: (files, onProgress) => {
    const formData = new FormData()
    files.forEach(file => {
      formData.append('files', file)
    })
    return client.post('/documents/upload', formData, {
      headers: { 'Content-Type': 'multipart/form-data' },
      onUploadProgress: onProgress,
    })
  },

  list: () => client.get('/documents'),

  get: (id) => client.get(`/documents/${id}`),

  delete: (id) => client.delete(`/documents/${id}`),

  deleteAll: () => client.delete('/documents'),
}

// Chat API
export const chatApi = {
  send: (message, conversationId = null) => {
    return client.post('/chat', {
      message,
      conversation_id: conversationId,
    })
  },
}

// Conversations API
export const conversationsApi = {
  list: () => client.get('/conversations'),

  get: (id) => client.get(`/conversations/${id}`),

  create: (title = null) => client.post('/conversations', { title }),

  updateTitle: (id, title) => client.put(`/conversations/${id}/title`, { title }),

  delete: (id) => client.delete(`/conversations/${id}`),

  deleteAll: () => client.delete('/conversations'),
}

// Health API
export const healthApi = {
  check: () => client.get('/health'),
}

export default client
