import axios from 'axios';

const API_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000/api/v1';

// Create axios instance
const api = axios.create({
  baseURL: API_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Request interceptor - Add auth token
api.interceptors.request.use(
  (config) => {
    const token = localStorage.getItem('token');
    if (token) {
      config.headers.Authorization = `Bearer ${token}`;
    }
    return config;
  },
  (error) => Promise.reject(error)
);

// Response interceptor - Handle token refresh
api.interceptors.response.use(
  (response) => response,
  async (error) => {
    const originalRequest = error.config;

    // If error is 401 and we haven't tried to refresh yet
    if (error.response?.status === 401 && !originalRequest._retry) {
      originalRequest._retry = true;

      try {
        const refreshToken = localStorage.getItem('refresh');
        const response = await axios.post(`${API_URL}/auth/refresh/`, {
          refresh: refreshToken,
        });

        const { access } = response.data;
        localStorage.setItem('token', access);

        // Retry original request with new token
        originalRequest.headers.Authorization = `Bearer ${access}`;
        return api(originalRequest);
      } catch (refreshError) {
        // Refresh failed - logout user
        localStorage.removeItem('token');
        localStorage.removeItem('refresh');
        window.location.href = '/login';
        return Promise.reject(refreshError);
      }
    }

    return Promise.reject(error);
  }
);

export default api;

// API service functions
export const authAPI = {
  login: (email, password) => api.post('/auth/login/', { email, password }),
  register: (userData) => api.post('/accounts/users/', userData),
  logout: () => api.post('/auth/logout/'),
  refresh: (refresh) => api.post('/auth/refresh/', { refresh }),
  getProfile: () => api.get('/accounts/users/me/'),
};

export const patientAPI = {
  list: (params) => api.get('/patients/patients/', { params }),
  get: (id) => api.get(`/patients/patients/${id}/`),
  create: (data) => api.post('/patients/patients/', data),
  update: (id, data) => api.put(`/patients/patients/${id}/`, data),
  delete: (id) => api.delete(`/patients/patients/${id}/`),
};

export const appointmentAPI = {
  list: (params) => api.get('/appointments/appointments/', { params }),
  get: (id) => api.get(`/appointments/appointments/${id}/`),
  create: (data) => api.post('/appointments/appointments/', data),
  update: (id, data) => api.put(`/appointments/appointments/${id}/`, data),
  cancel: (id) => api.post(`/appointments/appointments/${id}/cancel/`),
  getAvailableSlots: (doctorId, date) => 
    api.get(`/appointments/appointments/available_slots/`, { 
      params: { doctor_id: doctorId, date } 
    }),
};

export const chatAPI = {
  sendMessage: (message, language, conversationId) => 
    api.post('/ai-assistant/chatbot/chat/', { 
      message, 
      language, 
      conversation_id: conversationId 
    }),
  getConversations: () => api.get('/ai-assistant/conversations/'),
  getConversation: (id) => api.get(`/ai-assistant/conversations/${id}/`),
  rateConversation: (id, rating, feedback) => 
    api.post(`/ai-assistant/conversations/${id}/rate_conversation/`, { 
      rating, 
      feedback 
    }),
};

export const prescriptionAPI = {
  list: (params) => api.get('/prescriptions/prescriptions/', { params }),
  get: (id) => api.get(`/prescriptions/prescriptions/${id}/`),
  create: (data) => api.post('/prescriptions/prescriptions/', data),
  update: (id, data) => api.put(`/prescriptions/prescriptions/${id}/`, data),
  getMedications: () => api.get('/prescriptions/medications/'),
};

export const labAPI = {
  getResults: (params) => api.get('/laboratory/results/', { params }),
  getResult: (id) => api.get(`/laboratory/results/${id}/`),
  orderTest: (data) => api.post('/laboratory/orders/', data),
  getTests: () => api.get('/laboratory/tests/'),
};

export const telemedicineAPI = {
  getSessions: (params) => api.get('/telemedicine/sessions/', { params }),
  getSession: (id) => api.get(`/telemedicine/sessions/${id}/`),
  createSession: (data) => api.post('/telemedicine/sessions/', data),
  joinSession: (id) => api.post(`/telemedicine/sessions/${id}/join/`),
  endSession: (id) => api.post(`/telemedicine/sessions/${id}/end/`),
};

export const dashboardAPI = {
  getStats: () => api.get('/dashboard/stats/'),
  getAppointmentTrends: () => api.get('/dashboard/appointment-trends/'),
  getDepartmentLoad: () => api.get('/dashboard/department-load/'),
  getRevenue: (params) => api.get('/dashboard/revenue/', { params }),
};

export const translationAPI = {
  translate: (text, sourceLang, targetLang) => 
    api.post('/ai-assistant/translation/translate/', {
      text,
      source_language: sourceLang,
      target_language: targetLang,
    }),
  getSupportedLanguages: () => 
    api.get('/ai-assistant/translation/supported_languages/'),
};

export const notificationAPI = {
  list: (params) => api.get('/notifications/notifications/', { params }),
  markAsRead: (id) => api.post(`/notifications/notifications/${id}/mark_as_read/`),
  markAllAsRead: () => api.post('/notifications/notifications/mark_all_as_read/'),
  getUnreadCount: () => api.get('/notifications/notifications/unread_count/'),
};
