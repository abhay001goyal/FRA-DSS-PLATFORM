import axios from 'axios';

const API_BASE_URL = process.env.REACT_APP_API_BASE_URL || 'http://localhost:8000';

const api = axios.create({
  baseURL: `${API_BASE_URL}/api/v1`,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Claims API
export const claimsAPI = {
  getAll: () => api.get('/claims'),
  getById: (id) => api.get(`/claims/${id}`),
  create: (data) => api.post('/claims', data),
  update: (id, data) => api.put(`/claims/${id}`, data),
  delete: (id) => api.delete(`/claims/${id}`),
};

// Analytics API
export const analyticsAPI = {
  getStats: () => api.get('/analytics/stats'),
  getClaimsByStatus: () => api.get('/analytics/claims-by-status'),
  getClaimsByRegion: () => api.get('/analytics/claims-by-region'),
};

// Schemes API
export const schemesAPI = {
  getAll: () => api.get('/schemes'),
  getRecommendations: (communityData) => api.post('/schemes/recommend', communityData),
};

export default api;