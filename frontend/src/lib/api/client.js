import axios from 'axios';

const API_BASE_URL = 'http://localhost:8000/api/v1';

export const apiClient = axios.create({
  baseURL: API_BASE_URL,
  timeout: 10000,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Interceptor for error handling and offline simulation
apiClient.interceptors.response.use(
  (response) => {
    // Backend standardizes responses as { success: true, data: { ... } }
    if (response.data && response.data.success && response.data.data !== undefined) {
      return response.data.data;
    }
    return response.data;
  },
  (error) => {
    if (!error.response) {
      console.error('Network Error - Backend is offline or unreachable');
    }
    return Promise.reject(error);
  }
);
