import axios from 'axios';

const API_BASE = import.meta.env.VITE_API_URL || '';

const api = axios.create({
  baseURL: API_BASE,
  headers: {
    'Content-Type': 'application/json',
  },
});

api.interceptors.request.use((config) => {
  const token = localStorage.getItem('memomind_token');
  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

export const authApi = {
  register: (data) => api.post('/api/auth/register', data),
  login: (data) => api.post('/api/auth/login', data),
  me: () => api.get('/api/auth/me'),
};

export const chatApi = {
  listConversations: () => api.get('/api/conversations'),
  createConversation: (title = 'New Chat') => api.post('/api/conversations', { title }),
  getConversation: (id) => api.get(`/api/conversations/${id}`),
  renameConversation: (id, title) => api.patch(`/api/conversations/${id}`, { title }),
  deleteConversation: (id) => api.delete(`/api/conversations/${id}`),
  sendMessage: (conversationId, message, attachmentIds = []) =>
    api.post('/api/chat', {
      conversation_id: conversationId,
      message,
      attachment_ids: attachmentIds,
    }),
  editMessage: (messageId, message) =>
    api.put(`/api/chat/messages/${messageId}`, { message }),
};

export const filesApi = {
  list: () => api.get('/api/files'),
  upload: (file, fileKind = null, conversationId = null) => {
    const form = new FormData();
    form.append('file', file);
    if (fileKind) form.append('file_kind', fileKind);
    if (conversationId) form.append('conversation_id', String(conversationId));
    return api.post('/api/files/upload', form, {
      headers: { 'Content-Type': 'multipart/form-data' },
    });
  },
  downloadUrl: (fileId) => {
    const token = localStorage.getItem('memomind_token') || '';
    return `${API_BASE}/api/files/${fileId}/download?token=${encodeURIComponent(token)}`;
  },
  remove: (fileId) => api.delete(`/api/files/${fileId}`),
};

export const memoryApi = {
  list: (category = 'all') =>
    api.get('/api/memories', { params: category !== 'all' ? { category } : {} }),
  search: (q) => api.get('/api/memories/search', { params: { q } }),
  create: (data) => api.post('/api/memories', data),
  update: (id, data) => api.put(`/api/memories/${id}`, data),
  remove: (id) => api.delete(`/api/memories/${id}`),
};

export const feedbackApi = {
  submit: (data) => api.post('/api/feedback', data),
};

export const analyticsApi = {
  getAnalytics: () => api.get('/api/analytics'),
  getSystemStatus: () => api.get('/api/settings/status'),
};

export default api;
