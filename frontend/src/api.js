import axios from 'axios';

// Create axios instance with base URL
const api = axios.create({
  baseURL: 'http://localhost:8000', // Using localhost instead of 127.0.0.1 for consistency
  headers: {
    'Content-Type': 'application/json',
  },
  timeout: 30000, // 30 seconds for longer operations
});

// Initialize with token if available
const token = localStorage.getItem('token');
if (token) {
  api.defaults.headers.common['Authorization'] = `Bearer ${token}`;
  console.log('Loaded auth token from storage:', token);
}

// Add request interceptor to include auth token
api.interceptors.request.use(
  (config) => {
    const token = localStorage.getItem('token');
    console.log('[DEBUG] API Request:', config.method?.toUpperCase(), config.url);
    console.log('[DEBUG] Token from localStorage:', token ? 'Present' : 'Missing');
    if (token) {
      config.headers.Authorization = `Bearer ${token}`;
      console.log('[DEBUG] Authorization header set');
    } else {
      console.log('[DEBUG] No token available for request');
    }
    return config;
  },
  (error) => {
    console.error('[DEBUG] Request interceptor error:', error);
    return Promise.reject(error);
  }
);

// Add response interceptor to handle errors
api.interceptors.response.use(
  (response) => {
    console.log('[DEBUG] API Response:', response.status, response.config.url, response.data ? 'Data received' : 'No data');
    return response;
  },
  (error) => {
    console.error('[DEBUG] API Error:', error.message);
    
    if (error.response) {
      // The request was made and the server responded with a status code
      // that falls out of the range of 2xx
      console.error('[DEBUG] Error Response:', {
        status: error.response.status,
        data: error.response.data,
        headers: error.response.headers
      });
    } else if (error.request) {
      // The request was made but no response was received
      console.error('[DEBUG] Error Request:', error.request);
    } else {
      // Something happened in setting up the request that triggered an Error
      console.error('[DEBUG] Error Message:', error.message);
    }
    
    return Promise.reject(error);
  }
);

// Export the configured axios instance
export default api;

// Additional API helper functions
export const updateTicketStatus = async (ticketId, status) => {
  try {
    const response = await api.post(`/tickets/${ticketId}/update-status`, { status });
    return response.data;
  } catch (error) {
    console.error('Error updating ticket status:', error);
    throw error;
  }
};
