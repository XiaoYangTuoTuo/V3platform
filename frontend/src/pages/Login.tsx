import React from 'react';
import { Navigate } from 'react-router-dom';
import { useAuth } from '../contexts/AuthContext';
import { BookOpen } from 'lucide-react';
import { LoginForm } from '@/features/auth/components/LoginForm';

export const Login: React.FC = () => {
  const { isAuthenticated, loading } = useAuth();

  // Show loading state while checking auth
  if (loading) {
    return (
      <div className="min-h-screen flex items-center justify-center" style={{ background: 'linear-gradient(135deg, #E0E7FF 0%, #FFFFFF 50%, #E0E7FF 100%)' }}>
        <div className="text-lg" style={{ color: '#6366F1' }}>加载中...</div>
      </div>
    );
  }

  // If already authenticated, redirect to dashboard
  if (isAuthenticated) {
    return <Navigate to="/dashboard" replace />;
  }

  return (
    <div className="min-h-screen flex items-center justify-center" style={{ background: 'linear-gradient(135deg, #E0E7FF 0%, #FFFFFF 50%, #E0E7FF 100%)' }}>
      <div className="w-full max-w-md">
        <div className="flex flex-col items-center mb-8">
          <div className="flex items-center justify-center w-16 h-16 rounded-xl mb-4 shadow-lg" style={{ background: 'linear-gradient(135deg, #6366F1 0%, #8B5CF6 100%)' }}>
            <BookOpen className="w-8 h-8 text-white" />
          </div>
          <h1 className="text-3xl font-bold text-gray-800 tracking-tight">文献学教学智慧平台</h1>
          <p className="text-sm text-gray-500 mt-2 font-medium">V3.0 教学管理系统</p>
        </div>

        <LoginForm />

        <div className="mt-8 text-center text-xs text-gray-400">
          © 2025 文献学教学智慧平台. All rights reserved.
        </div>
      </div>
    </div>
  );
};
