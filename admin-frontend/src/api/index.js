/**
 * API请求封装
 */

import axios from 'axios'
import { ElMessage } from 'element-plus'

const api = axios.create({
  baseURL: '/api',
  timeout: 30000,
  headers: {
    'Content-Type': 'application/json'
  }
})

// 请求拦截器
api.interceptors.request.use(
  config => {
    const token = localStorage.getItem('admin_token')
    if (token) {
      config.headers.Authorization = `Bearer ${token}`
    }
    return config
  },
  error => {
    return Promise.reject(error)
  }
)

// 响应拦截器
api.interceptors.response.use(
  response => {
    return response.data
  },
  error => {
    const message = error.response?.data?.detail || error.message || '请求失败'
    ElMessage.error(message)

    if (error.response?.status === 401) {
      localStorage.removeItem('admin_token')
      window.location.href = '/login'
    }

    return Promise.reject(error)
  }
)

// 对话相关API
export const chatApi = {
  getHistory: (userId, params) => api.get(`/chat/history/${userId}`, { params }),
  getContext: (sessionId) => api.get(`/chat/context/${sessionId}`),
  clearContext: (sessionId) => api.delete(`/chat/context/${sessionId}`)
}

// 语音相关API
export const voiceApi = {
  recognize: (formData) => api.post('/voice/recognize', formData, {
    headers: { 'Content-Type': 'multipart/form-data' }
  }),
  synthesize: (data) => api.post('/voice/synthesize', data),
  listVoices: () => api.get('/voice/voices')
}

// 景点相关API
export const attractionApi = {
  list: (params) => api.get('/attractions', { params }),
  get: (id) => api.get(`/attractions/${id}`),
  create: (data) => api.post('/attractions', data),
  update: (id, data) => api.put(`/attractions/${id}`, data),
  delete: (id) => api.delete(`/attractions/${id}`),
  getCategories: () => api.get('/attractions/categories/list')
}

// 路线相关API
export const routeApi = {
  recommend: (data) => api.post('/routes/recommend', data),
  listPredefined: () => api.get('/routes/predefined'),
  getPredefined: (id) => api.get(`/routes/predefined/${id}`),
  getPopular: (params) => api.get('/routes/popular', { params })
}

// 分析相关API
export const analyticsApi = {
  getDashboard: () => api.get('/analytics/dashboard'),
  getUserAnalytics: (userId) => api.get(`/analytics/user/${userId}`),
  getSatisfaction: (params) => api.get('/analytics/satisfaction', { params }),
  exportData: (params) => api.get('/analytics/export', { params })
}

// 知识库相关API
export const knowledgeApi = {
  uploadDocument: (formData) => api.post('/knowledge/upload', formData, {
    headers: { 'Content-Type': 'multipart/form-data' }
  }),
  uploadText: (data) => api.post('/knowledge/upload/text', data),
  listDocuments: (params) => api.get('/knowledge/documents', { params }),
  getDocument: (id) => api.get(`/knowledge/documents/${id}`),
  deleteDocument: (id) => api.delete(`/knowledge/documents/${id}`),
  search: (data) => api.post('/knowledge/search', data),
  addQAPair: (data) => api.post('/knowledge/qa-pairs', data),
  listQAPairs: (params) => api.get('/knowledge/qa-pairs', { params }),
  getGraph: () => api.get('/knowledge/graph')
}

// 数字人相关API
export const digitalHumanApi = {
  listConfigs: () => api.get('/digital-human/configs'),
  getConfig: (id) => api.get(`/digital-human/configs/${id}`),
  createConfig: (data) => api.post('/digital-human/configs', data),
  updateConfig: (id, data) => api.put(`/digital-human/configs/${id}`, data),
  deleteConfig: (id) => api.delete(`/digital-human/configs/${id}`),
  listPersonalities: () => api.get('/digital-human/personalities')
}

export default api
