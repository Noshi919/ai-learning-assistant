import axios from 'axios';

const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000';

const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

export const chatService = {
  /**
   * Send a message to the AI assistant
   */
  sendMessage: async (message, sessionId, learnerId = null) => {
    try {
      const response = await api.post('/chat', {
        message,
        session_id: sessionId,
        learner_id: learnerId
      });
      return response.data;
    } catch (error) {
      console.error('Error sending message:', error);
      throw error;
    }
  },

  /**
   * Create a new session
   */
  createSession: async () => {
    try {
      const response = await api.post('/session/new');
      return response.data.session_id;
    } catch (error) {
      console.error('Error creating session:', error);
      throw error;
    }
  },

  /**
   * Health check
   */
  healthCheck: async () => {
    try {
      const response = await api.get('/health');
      return response.data;
    } catch (error) {
      console.error('Error in health check:', error);
      throw error;
    }
  }
};

export const profileService = {
  createProfile: async (profileData) => {
    const response = await api.post('/profiles', profileData);
    return response.data;
  },
  getProfile: async (learnerId) => {
    const response = await api.get(`/profiles/${learnerId}`);
    return response.data;
  },
  updateProfile: async (learnerId, updates) => {
    const response = await api.patch(`/profiles/${learnerId}`, updates);
    return response.data;
  }
};

export const studyPlanService = {
  createPlan: async (planData) => {
    const response = await api.post('/study-plans', planData);
    return response.data;
  },
  getActivePlan: async (learnerId) => {
    const response = await api.get(`/study-plans/active/${learnerId}`);
    return response.data;
  }
};

export const progressService = {
  logProgress: async (progressData) => {
    const response = await api.post('/progress', progressData);
    return response.data;
  },
  getLogs: async (learnerId) => {
    const response = await api.get(`/progress/${learnerId}`);
    return response.data;
  }
};

export const assessmentService = {
  saveResult: async (resultData) => {
    const response = await api.post('/assessments', resultData);
    return response.data;
  }
};

export default api;
