import api, { APIResponse } from '@/lib/api';
import { User } from '@/types';
import { LoginDTO } from '../types';
// Actually I defined LoginDTO in backend but not frontend types yet. I'll add it.



export interface AuthResponse {
    access_token: string;
    token_type: string;
}

export const authService = {
    login: async (data: LoginDTO): Promise<AuthResponse> => {
        const response = await api.post<APIResponse<AuthResponse>>('/auth/login', data);
        return response.data.data;
    },

    getCurrentUser: async (): Promise<User> => {
        const response = await api.get<APIResponse<User>>('/auth/me');
        return response.data.data;
    },

    logout: () => {
        localStorage.removeItem('token');
        window.location.href = '/login';
    }
};
