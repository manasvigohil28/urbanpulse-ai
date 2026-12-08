import axios from 'axios';
import { apiClient } from './client';
import { API_CONFIG } from '../../config/api';

export const dashboardApi = {
  getOverview: () => apiClient.get('/dashboard'),
};

export const observeApi = {
  getObserveData: () => apiClient.get('/observe'),
};

export const predictApi = {
  getPredictData: () => apiClient.get('/predict'),
};

export const optimizeApi = {
  getOptimizeData: () => apiClient.get('/optimize'),
};

export const simulateApi = {
  getSimulateData: () => apiClient.get('/simulate'),
};

export const measureApi = {
  getMeasureData: () => apiClient.get('/measure'),
};

export const reportsApi = {
  getReportsData: () => apiClient.get('/reports'),
  generateReport: (type) => apiClient.post('/reports/generate', { report_type: type }),
};

export const copilotApi = {
  getHistory: () => apiClient.get('/copilot/history'),
  sendMessage: (message) => apiClient.post('/copilot/chat', { message, context_id: '' }),
};

export const systemApi = {
  getHealth: () => axios.get(`${API_CONFIG.BASE_URL}/health`).then(res => res.data),
};

export const missionApi = {
  getMissionState: () => apiClient.get('/mission-state'),
};
