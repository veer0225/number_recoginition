import axios, { AxiosResponse } from 'axios';

const API_BASE_URL = process.env.REACT_APP_API_URL || 'http://localhost:8000/api/v1';

// Create axios instance
const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Request interceptor to add auth token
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

// Response interceptor to handle auth errors
api.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response?.status === 401) {
      localStorage.removeItem('access_token');
      window.location.href = '/login';
    }
    return Promise.reject(error);
  }
);

// Types
export interface Plate {
  id: number;
  plate_number: string;
  confidence: number;
  country: string;
  state?: string;
  source_type: string;
  source_file?: string;
  frame_number?: number;
  x_min?: number;
  y_min?: number;
  x_max?: number;
  y_max?: number;
  processing_time?: number;
  model_version?: string;
  vehicle_type?: string;
  color?: string;
  make?: string;
  model?: string;
  is_verified: boolean;
  is_blacklisted: boolean;
  detected_at: string;
  created_at: string;
  updated_at?: string;
  notes?: string;
}

export interface ProcessingJob {
  id: number;
  name: string;
  description?: string;
  source_type: string;
  source_files?: string;
  total_files: number;
  processed_files: number;
  status: 'pending' | 'processing' | 'completed' | 'failed' | 'cancelled';
  progress_percentage: number;
  total_plates_detected: number;
  successful_detections: number;
  failed_detections: number;
  started_at?: string;
  completed_at?: string;
  total_processing_time?: number;
  error_message?: string;
  created_at: string;
  updated_at?: string;
}

export interface User {
  id: number;
  username: string;
  email: string;
  full_name?: string;
  is_active: boolean;
  is_superuser: boolean;
  created_at: string;
  last_login?: string;
}

export interface LoginResponse {
  access_token: string;
  token_type: string;
  expires_in: number;
}

export interface DashboardStats {
  overview: {
    total_plates: number;
    plates_today: number;
    total_jobs: number;
    active_jobs: number;
    average_confidence: number;
    success_rate: number;
  };
  recent_plates: Array<{
    id: number;
    plate_number: string;
    confidence: number;
    detected_at: string;
    source_type: string;
  }>;
  recent_jobs: Array<{
    id: number;
    name: string;
    status: string;
    progress: number;
    created_at: string;
  }>;
}

// Auth API
export const authApi = {
  login: async (username: string, password: string): Promise<LoginResponse> => {
    const formData = new FormData();
    formData.append('username', username);
    formData.append('password', password);
    
    const response: AxiosResponse<LoginResponse> = await api.post('/auth/login', formData, {
      headers: {
        'Content-Type': 'multipart/form-data',
      },
    });
    return response.data;
  },

  register: async (userData: {
    username: string;
    email: string;
    password: string;
    full_name?: string;
  }): Promise<User> => {
    const response: AxiosResponse<User> = await api.post('/auth/register', userData);
    return response.data;
  },

  getCurrentUser: async (): Promise<User> => {
    const response: AxiosResponse<User> = await api.get('/auth/me');
    return response.data;
  },

  logout: async (): Promise<void> => {
    await api.post('/auth/logout');
  },
};

// Upload API
export const uploadApi = {
  uploadImage: async (file: File): Promise<Plate[]> => {
    const formData = new FormData();
    formData.append('file', file);
    
    const response: AxiosResponse<Plate[]> = await api.post('/upload/image', formData, {
      headers: {
        'Content-Type': 'multipart/form-data',
      },
    });
    return response.data;
  },

  uploadVideo: async (file: File, maxFrames?: number): Promise<ProcessingJob> => {
    const formData = new FormData();
    formData.append('file', file);
    if (maxFrames) {
      formData.append('max_frames', maxFrames.toString());
    }
    
    const response: AxiosResponse<ProcessingJob> = await api.post('/upload/video', formData, {
      headers: {
        'Content-Type': 'multipart/form-data',
      },
    });
    return response.data;
  },

  uploadBatch: async (files: File[]): Promise<ProcessingJob> => {
    const formData = new FormData();
    files.forEach(file => {
      formData.append('files', file);
    });
    
    const response: AxiosResponse<ProcessingJob> = await api.post('/upload/batch', formData, {
      headers: {
        'Content-Type': 'multipart/form-data',
      },
    });
    return response.data;
  },
};

// Plates API
export const platesApi = {
  getPlates: async (params?: {
    skip?: number;
    limit?: number;
    search?: string;
    country?: string;
    min_confidence?: number;
    source_type?: string;
    verified_only?: boolean;
  }): Promise<Plate[]> => {
    const response: AxiosResponse<Plate[]> = await api.get('/plates', { params });
    return response.data;
  },

  getPlate: async (id: number): Promise<Plate> => {
    const response: AxiosResponse<Plate> = await api.get(`/plates/${id}`);
    return response.data;
  },

  updatePlate: async (id: number, data: Partial<Plate>): Promise<Plate> => {
    const response: AxiosResponse<Plate> = await api.put(`/plates/${id}`, data);
    return response.data;
  },

  deletePlate: async (id: number): Promise<void> => {
    await api.delete(`/plates/${id}`);
  },

  verifyPlate: async (id: number): Promise<void> => {
    await api.post(`/plates/${id}/verify`);
  },

  blacklistPlate: async (id: number): Promise<void> => {
    await api.post(`/plates/${id}/blacklist`);
  },

  searchPlate: async (plateNumber: string): Promise<{
    plate_number: string;
    count: number;
    plates: Plate[];
  }> => {
    const response = await api.get(`/plates/search/${plateNumber}`);
    return response.data;
  },

  exportPlates: async (startDate?: string, endDate?: string): Promise<{
    message: string;
    data: string;
    format: string;
  }> => {
    const response = await api.get('/plates/export/csv', {
      params: { start_date: startDate, end_date: endDate }
    });
    return response.data;
  },
};

// Jobs API
export const jobsApi = {
  getJobs: async (params?: {
    skip?: number;
    limit?: number;
    status?: string;
    source_type?: string;
  }): Promise<ProcessingJob[]> => {
    const response: AxiosResponse<ProcessingJob[]> = await api.get('/jobs', { params });
    return response.data;
  },

  getJob: async (id: number): Promise<ProcessingJob> => {
    const response: AxiosResponse<ProcessingJob> = await api.get(`/jobs/${id}`);
    return response.data;
  },

  cancelJob: async (id: number): Promise<void> => {
    await api.post(`/jobs/${id}/cancel`);
  },

  getJobProgress: async (id: number): Promise<{
    job_id: number;
    status: string;
    progress_percentage: number;
    processed_files: number;
    total_files: number;
    total_plates_detected: number;
    estimated_time_remaining?: number;
  }> => {
    const response = await api.get(`/jobs/${id}/progress`);
    return response.data;
  },

  getJobResults: async (id: number, skip?: number, limit?: number): Promise<{
    job_id: number;
    total_results: number;
    results: any[];
  }> => {
    const response = await api.get(`/jobs/${id}/results`, {
      params: { skip, limit }
    });
    return response.data;
  },
};

// Analytics API
export const analyticsApi = {
  getDashboardStats: async (): Promise<DashboardStats> => {
    const response: AxiosResponse<DashboardStats> = await api.get('/analytics/dashboard');
    return response.data;
  },

  getProcessingStats: async (days: number = 7): Promise<any> => {
    const response = await api.get('/analytics/processing-stats', {
      params: { days }
    });
    return response.data;
  },

  getAccuracyMetrics: async (): Promise<any> => {
    const response = await api.get('/analytics/accuracy-metrics');
    return response.data;
  },

  getTopPlates: async (limit: number = 10, days: number = 30): Promise<any[]> => {
    const response = await api.get('/analytics/top-plates', {
      params: { limit, days }
    });
    return response.data;
  },

  getSourceBreakdown: async (days: number = 30): Promise<any> => {
    const response = await api.get('/analytics/source-breakdown', {
      params: { days }
    });
    return response.data;
  },

  getConfidenceDistribution: async (): Promise<any[]> => {
    const response = await api.get('/analytics/confidence-distribution');
    return response.data;
  },

  getHourlyActivity: async (date?: string): Promise<any> => {
    const response = await api.get('/analytics/hourly-activity', {
      params: { date }
    });
    return response.data;
  },

  getPerformanceTrends: async (days: number = 30): Promise<any> => {
    const response = await api.get('/analytics/performance-trends', {
      params: { days }
    });
    return response.data;
  },
};

export default api;
