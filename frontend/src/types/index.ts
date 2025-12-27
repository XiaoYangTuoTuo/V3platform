export interface User {
  id: string;
  username: string;
  role: 'admin' | 'teacher' | 'student';
  avatar?: string;
  created_at?: string;
}

export interface Document {
  id: number;
  title: string;
  author?: string;
  dynasty?: string;
  version?: string;
  description?: string;
  cover_image?: string;
  parent_id?: number;
  created_at: string;
}

export interface Text {
  id: number;
  document_id: number;
  chapter?: string;
  sentence_index?: number;
  content: string;
  collation_notes?: string;
}

export interface CollationRecord {
  id: string;
  text_id: number;
  user_id: string;
  content: string;
  type: string;
  visibility: string;
  created_at: string;
}

export interface LoginRequest {
  username: string;
  password: string;
}

export interface LoginResponse {
  access_token: string;
  token_type: string;
  user: User;
}
