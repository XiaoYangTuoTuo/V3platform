import React from 'react';
import { BrowserRouter, Routes, Route, Navigate } from 'react-router-dom';
import { QueryClientProvider } from '@tanstack/react-query';
import { queryClient } from './lib/query-client';
import { AuthProvider, useAuth } from './contexts/AuthContext';
import { Layout } from './components/Layout';
import { Login } from './pages/Login';
import { Dashboard } from './pages/Dashboard';
import { Students } from './pages/Students';
import { Courses } from './pages/Courses';
import { Assignments } from './pages/Assignments';
import { Collations } from './pages/Collations';
import { AIAssistant } from './pages/AIAssistant';

const PrivateRoute: React.FC<{ children: React.ReactNode }> = ({ children }) => {
  const { isAuthenticated, loading } = useAuth();

  if (loading) {
    return (
      <div className="min-h-screen flex items-center justify-center">
        <div className="text-lg text-gray-600">加载中...</div>
      </div>
    );
  }

  return isAuthenticated ? <>{children}</> : <Navigate to="/login" />;
};

function App() {
  return (
    <QueryClientProvider client={queryClient}>
      <BrowserRouter>
        <AuthProvider>
          <Routes>
            <Route path="/login" element={<Login />} />
            <Route
              path="/*"
              element={
                <PrivateRoute>
                  <Layout />
                </PrivateRoute>
              }
            >
              <Route index element={<Navigate to="/dashboard" replace />} />
              <Route path="dashboard" element={<Dashboard />} />
              <Route path="students" element={<Students />} />
              <Route path="courses" element={<Courses />} />
              <Route path="assignments" element={<Assignments />} />
              <Route path="documents" element={<div className="text-center py-20 text-gray-600">资源管理页面 - 开发中</div>} />
              <Route path="collations" element={<Collations />} />
              <Route path="knowledge-graph" element={<div className="text-center py-20 text-gray-600">知识图谱工坊 - 开发中</div>} />
              <Route path="ai-assistant" element={<AIAssistant />} />
              <Route path="co-reading" element={<div className="text-center py-20 text-gray-600">典籍共读空间 - 开发中</div>} />
              <Route path="points" element={<div className="text-center py-20 text-gray-600">墨香积分系统 - 开发中</div>} />
              <Route path="analytics" element={<div className="text-center py-20 text-gray-600">学情分析面板 - 开发中</div>} />
              <Route path="users" element={<div className="text-center py-20 text-gray-600">用户管理页面 - 开发中</div>} />
            </Route>
          </Routes>
        </AuthProvider>
      </BrowserRouter>
    </QueryClientProvider>
  );
}

export default App;
