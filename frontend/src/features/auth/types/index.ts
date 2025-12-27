export interface User {
    id: string;
    username: string;
    role: 'admin' | 'teacher' | 'student';
    avatar?: string;
    created_at?: string;
}

export interface LoginResponse {
    access_token: string;
    token_type: string;
}

export interface LoginDTO {
    username: string;
    password: string;
}
