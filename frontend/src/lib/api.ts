import axios, { AxiosInstance, AxiosError, InternalAxiosRequestConfig } from 'axios';

// Define the standard response structure based on backend ResponseModel
export interface APIResponse<T = any> {
    success: boolean;
    message: string;
    data: T;
    error?: {
        code: string;
        message: string;
        details?: any;
    };
    meta?: {
        page: number;
        per_page: number;
        total: number;
    };
}

const api: AxiosInstance = axios.create({
    // Use proxy path instead of full URL to avoid CORS issues
    baseURL: '/api/v1',
    timeout: 10000,
    headers: {
        'Content-Type': 'application/json',
    },
});

// Request Interceptor: Attach Token
api.interceptors.request.use(
    (config: InternalAxiosRequestConfig) => {
        const token = localStorage.getItem('token');
        if (token) {
            config.headers.Authorization = `Bearer ${token}`;
        }
        return config;
    },
    (error) => Promise.reject(error)
);

// Response Interceptor: Standardize Errors
api.interceptors.response.use(
    (response) => {
        // If backend returns 200 but success is false (business logic error), reject it
        if (response.data && response.data.success === false) {
            return Promise.reject(new Error(response.data.message || 'Operation failed'));
        }
        return response;
    },
    (error: AxiosError<APIResponse>) => {
        const status = error.response?.status;
        const data = error.response?.data;
        const requestUrl = error.config?.url || '';

        // Handle 401 Unauthorized
        // We only force a redirect if the failure is on an explicit auth endpoint
        // or getting current user profile, which means the session is definitely dead.
        const isAuthEndpoint = requestUrl.includes('/auth/login') || requestUrl.includes('/auth/me');

        if (status === 401 && isAuthEndpoint) {
            localStorage.removeItem('token');
            localStorage.removeItem('user');

            // Redirect to login ONLY if we're not already there to prevent infinite reload loop
            if (!window.location.pathname.includes('/login')) {
                window.location.href = '/login';
            }
        }

        // Construct a readable error message
        const message = data?.message || data?.error?.message || error.message || 'An unknown error occurred';

        return Promise.reject(error);
    }
);

export default api;
