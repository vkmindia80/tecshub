import axios from 'axios';

const API_BASE_URL = process.env.REACT_APP_BACKEND_URL || 'http://localhost:8001';

const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Request interceptor to add token
api.interceptors.request.use(
  (config) => {
    const token = localStorage.getItem('access_token');
    if (token) {
      config.headers.Authorization = `Bearer ${token}`;
    }
    return config;
  },
  (error) => {
    return Promise.reject(error);
  }
);

// Response interceptor to handle token refresh
api.interceptors.response.use(
  (response) => response,
  async (error) => {
    const originalRequest = error.config;

    if (error.response?.status === 401 && !originalRequest._retry) {
      originalRequest._retry = true;

      try {
        const refreshToken = localStorage.getItem('refresh_token');
        if (refreshToken) {
          const response = await axios.post(`${API_BASE_URL}/api/auth/refresh`, {
            refresh_token: refreshToken,
          });

          const { access_token, refresh_token } = response.data;
          localStorage.setItem('access_token', access_token);
          localStorage.setItem('refresh_token', refresh_token);

          originalRequest.headers.Authorization = `Bearer ${access_token}`;
          return api(originalRequest);
        }
      } catch (refreshError) {
        localStorage.clear();
        window.location.href = '/login';
        return Promise.reject(refreshError);
      }
    }

    return Promise.reject(error);
  }
);

export const authService = {
  register: async (data) => {
    const response = await api.post('/api/auth/register', data);
    return response.data;
  },

  login: async (email, password, tenant_subdomain = null) => {
    const response = await api.post('/api/auth/login', {
      email,
      password,
      tenant_subdomain,
    });
    const { access_token, refresh_token, user } = response.data;
    localStorage.setItem('access_token', access_token);
    localStorage.setItem('refresh_token', refresh_token);
    localStorage.setItem('user', JSON.stringify(user));
    return response.data;
  },

  logout: async () => {
    try {
      await api.post('/api/auth/logout');
    } finally {
      localStorage.clear();
    }
  },

  getCurrentUser: async () => {
    const response = await api.get('/api/auth/me');
    return response.data;
  },
};

export const tenantService = {
  createTenant: async (data) => {
    const response = await api.post('/api/tenants', data);
    return response.data;
  },

  getTenantBySubdomain: async (subdomain) => {
    const response = await api.get(`/api/tenants/subdomain/${subdomain}`);
    return response.data;
  },

  getTenant: async (tenantId) => {
    const response = await api.get(`/api/tenants/${tenantId}`);
    return response.data;
  },

  updateTenant: async (tenantId, data) => {
    const response = await api.put(`/api/tenants/${tenantId}`, data);
    return response.data;
  },
};

export const userService = {
  createUser: async (data) => {
    const response = await api.post('/api/users', data);
    return response.data;
  },

  getUsers: async (skip = 0, limit = 100) => {
    const response = await api.get(`/api/users?skip=${skip}&limit=${limit}`);
    return response.data;
  },

  getUser: async (userId) => {
    const response = await api.get(`/api/users/${userId}`);
    return response.data;
  },

  updateUser: async (userId, data) => {
    const response = await api.put(`/api/users/${userId}`, data);
    return response.data;
  },

  deleteUser: async (userId) => {
    const response = await api.delete(`/api/users/${userId}`);
    return response.data;
  },
};

export const requisitionService = {
  createRequisition: async (data) => {
    const response = await api.post('/api/requisitions', data);
    return response.data;
  },

  getRequisitions: async (statusFilter = null, skip = 0, limit = 100) => {
    let url = `/api/requisitions?skip=${skip}&limit=${limit}`;
    if (statusFilter) {
      url += `&status_filter=${statusFilter}`;
    }
    const response = await api.get(url);
    return response.data;
  },

  getRequisition: async (requisitionId) => {
    const response = await api.get(`/api/requisitions/${requisitionId}`);
    return response.data;
  },

  updateRequisition: async (requisitionId, data) => {
    const response = await api.put(`/api/requisitions/${requisitionId}`, data);
    return response.data;
  },

  submitForApproval: async (requisitionId) => {
    const response = await api.post(`/api/requisitions/${requisitionId}/submit-for-approval`);
    return response.data;
  },

  approveRequisition: async (requisitionId) => {
    const response = await api.post(`/api/requisitions/${requisitionId}/approve`);
    return response.data;
  },

  rejectRequisition: async (requisitionId, reason) => {
    const response = await api.post(`/api/requisitions/${requisitionId}/reject?reason=${encodeURIComponent(reason)}`);
    return response.data;
  },

  deleteRequisition: async (requisitionId) => {
    const response = await api.delete(`/api/requisitions/${requisitionId}`);
    return response.data;
  },
};

export const candidateService = {
  createCandidate: async (data) => {
    const response = await api.post('/api/candidates', data);
    return response.data;
  },

  getCandidates: async (statusFilter = null, search = null, skills = null, skip = 0, limit = 100) => {
    let url = `/api/candidates?skip=${skip}&limit=${limit}`;
    if (statusFilter) {
      url += `&status_filter=${statusFilter}`;
    }
    if (search) {
      url += `&search=${encodeURIComponent(search)}`;
    }
    if (skills) {
      url += `&skills=${encodeURIComponent(skills)}`;
    }
    const response = await api.get(url);
    return response.data;
  },

  getCandidate: async (candidateId) => {
    const response = await api.get(`/api/candidates/${candidateId}`);
    return response.data;
  },

  updateCandidate: async (candidateId, data) => {
    const response = await api.put(`/api/candidates/${candidateId}`, data);
    return response.data;
  },

  uploadResume: async (candidateId, file) => {
    const formData = new FormData();
    formData.append('file', file);
    const response = await api.post(`/api/candidates/${candidateId}/upload-resume`, formData, {
      headers: {
        'Content-Type': 'multipart/form-data',
      },
    });
    return response.data;
  },

  downloadResume: async (candidateId) => {
    const response = await api.get(`/api/candidates/${candidateId}/download-resume`, {
      responseType: 'blob',
    });
    return response.data;
  },

  deleteCandidate: async (candidateId) => {
    const response = await api.delete(`/api/candidates/${candidateId}`);
    return response.data;
  },
};

export const applicationService = {
  submitApplication: async (data) => {
    const response = await api.post('/api/applications', data);
    return response.data;
  },

  getApplications: async (requisitionId = null, candidateId = null, statusFilter = null, skip = 0, limit = 100) => {
    let url = `/api/applications?skip=${skip}&limit=${limit}`;
    if (requisitionId) {
      url += `&requisition_id=${requisitionId}`;
    }
    if (candidateId) {
      url += `&candidate_id=${candidateId}`;
    }
    if (statusFilter) {
      url += `&status_filter=${statusFilter}`;
    }
    const response = await api.get(url);
    return response.data;
  },

  getApplication: async (applicationId) => {
    const response = await api.get(`/api/applications/${applicationId}`);
    return response.data;
  },

  updateApplicationStatus: async (applicationId, newStatus, notes = null, rejectionReason = null) => {
    let url = `/api/applications/${applicationId}/status?new_status=${newStatus}`;
    if (notes) {
      url += `&notes=${encodeURIComponent(notes)}`;
    }
    if (rejectionReason) {
      url += `&rejection_reason=${encodeURIComponent(rejectionReason)}`;
    }
    const response = await api.put(url);
    return response.data;
  },

  addNote: async (applicationId, note) => {
    const response = await api.post(`/api/applications/${applicationId}/notes?note=${encodeURIComponent(note)}`);
    return response.data;
  },

  getRequisitionApplications: async (requisitionId, statusFilter = null) => {
    let url = `/api/applications/requisition/${requisitionId}/applications`;
    if (statusFilter) {
      url += `?status_filter=${statusFilter}`;
    }
    const response = await api.get(url);
    return response.data;
  },

  withdrawApplication: async (applicationId) => {
    const response = await api.delete(`/api/applications/${applicationId}`);
    return response.data;
  },
};

export const vendorService = {
  getAssignedRequisitions: async (statusFilter = null, skip = 0, limit = 100) => {
    let url = `/api/requisitions/assigned-to-me?skip=${skip}&limit=${limit}`;
    if (statusFilter) {
      url += `&status_filter=${statusFilter}`;
    }
    const response = await api.get(url);
    return response.data;
  },

  assignVendors: async (requisitionId, vendorIds) => {
    const response = await api.post(`/api/requisitions/${requisitionId}/assign-vendors`, vendorIds);
    return response.data;
  },
};

export default api;
