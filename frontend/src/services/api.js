import axios from 'axios';

// Base URL for the API - update this when deploying
const BASE_URL = process.env.REACT_APP_API_URL || 'http://localhost:8000';

const api = axios.create({
  baseURL: BASE_URL,
  timeout: 30000, // 30 second timeout
  headers: {
    'Content-Type': 'application/json',
  },
});

// Session management
let currentSessionId = null;

export const setSessionId = (sessionId) => {
  currentSessionId = sessionId;
  if (sessionId) {
    api.defaults.headers['X-Session-ID'] = sessionId;
  } else {
    delete api.defaults.headers['X-Session-ID'];
  }
};

export const getCurrentSessionId = () => currentSessionId;

// Request interceptor for logging and session handling
api.interceptors.request.use(
  (config) => {
    console.log('API Request:', config.method?.toUpperCase(), config.url);

    // Add session ID to headers if available
    if (currentSessionId && !config.headers['X-Session-ID']) {
      config.headers['X-Session-ID'] = currentSessionId;
    }

    return config;
  },
  (error) => {
    console.error('API Request Error:', error);
    return Promise.reject(error);
  }
);

// Response interceptor for error handling and session management
api.interceptors.response.use(
  (response) => {
    console.log('API Response:', response.status, response.config.url);

    // Extract session ID from response if available
    if (response.data?.session_id && response.data.session_id !== currentSessionId) {
      setSessionId(response.data.session_id);
    }

    return response;
  },
  (error) => {
    console.error('API Response Error:', error.response?.status, error.response?.data);

    // Handle session-related errors
    if (error.response?.status === 404 && error.response?.data?.detail?.includes('Session')) {
      // Session expired, clear current session
      setSessionId(null);
    }

    return Promise.reject(error);
  }
);

export const sendMessage = async (message) => {
  try {
    const response = await api.post('/api/chat', { message });
    return response.data;
  } catch (error) {
    console.error('Error sending message:', error);

    if (error.code === 'ECONNABORTED') {
      throw new Error('Request timed out. Please try again.');
    }

    if (error.response?.status === 429) {
      throw new Error('Too many requests. Please wait a moment before trying again.');
    }

    if (error.response?.status === 500) {
      throw new Error('Server error. Please try again later.');
    }

    if (error.response?.data?.detail) {
      throw new Error(error.response.data.detail);
    }

    throw new Error('Unable to send message. Please check your connection and try again.');
  }
};

export const startNewSession = async () => {
  try {
    const response = await api.post('/api/new-session');
    const sessionId = response.data.session_id;
    setSessionId(sessionId);
    return response.data;
  } catch (error) {
    console.error('Error starting new session:', error);
    throw new Error('Unable to start new session. Please try again.');
  }
};

export const getConversationHistory = async (sessionId = currentSessionId) => {
  try {
    if (!sessionId) {
      throw new Error('No session ID available');
    }

    const response = await api.get(`/api/history/${sessionId}`);
    return response.data;
  } catch (error) {
    console.error('Error getting conversation history:', error);

    if (error.response?.status === 404) {
      throw new Error('Session not found or expired');
    }

    throw new Error('Unable to retrieve conversation history.');
  }
};

export const deleteSession = async (sessionId = currentSessionId) => {
  try {
    if (!sessionId) {
      throw new Error('No session ID available');
    }

    const response = await api.delete(`/api/session/${sessionId}`);

    // If we deleted the current session, clear it
    if (sessionId === currentSessionId) {
      setSessionId(null);
    }

    return response.data;
  } catch (error) {
    console.error('Error deleting session:', error);
    throw new Error('Unable to delete session.');
  }
};

export const checkApiHealth = async () => {
  try {
    const response = await api.get('/health');
    return response.data;
  } catch (error) {
    console.error('API health check failed:', error);
    return { status: 'unhealthy' };
  }
};

// Utility function to handle rate limiting
export const handleRateLimit = (error) => {
  if (error.response?.status === 429) {
    const retryAfter = error.response.headers['retry-after'];
    if (retryAfter) {
      return `Rate limited. Try again in ${retryAfter} seconds.`;
    }
    return 'Too many requests. Please wait a moment before trying again.';
  }
  return null;
};

export default api;
