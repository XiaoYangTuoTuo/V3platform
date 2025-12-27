import React, { createContext, useContext, useState, useEffect, useCallback } from 'react';
import { User } from '../types';
import { authService } from '../features/auth/services/auth.service';

interface AuthContextType {
  user: User | null;
  isAuthenticated: boolean;
  login: (username: string, password: string) => Promise<void>;
  logout: () => void;
  loading: boolean;
}

const AuthContext = createContext<AuthContextType | undefined>(undefined);

export const AuthProvider: React.FC<{ children: React.ReactNode }> = ({ children }) => {
  // Initialize user search synchronously from localStorage to prevent "logged out" blink
  const [user, setUser] = useState<User | null>(() => {
    const savedUser = localStorage.getItem('user');
    if (savedUser && savedUser !== 'undefined') {
      try {
        return JSON.parse(savedUser);
      } catch (e) {
        return null;
      }
    }
    return null;
  });

  const [loading, setLoading] = useState(true);

  useEffect(() => {
    // 使用AbortController防止内存泄漏
    const controller = new AbortController();
    let isMounted = true;

    const initAuth = async () => {
      const token = localStorage.getItem('token');

      if (token) {
        try {
          // Verify session with backend
          const userData = await authService.getCurrentUser();
          
          if (isMounted) {
            setUser(userData);
            localStorage.setItem('user', JSON.stringify(userData));
          }
        } catch (error: any) {
          // Only clear session if it's explicitly an authentication error (401)
          if (error.message?.includes('401') || error.response?.status === 401) {
            if (isMounted) {
              localStorage.removeItem('token');
              localStorage.removeItem('user');
              setUser(null);
            }
          }
        }
      } else {
        // No token, ensure user is null
        if (isMounted) {
          setUser(null);
          localStorage.removeItem('user');
        }
      }
      
      if (isMounted) {
        setLoading(false);
      }
    };

    initAuth();

    return () => {
      isMounted = false;
      controller.abort();
    };
  }, []); // 空依赖数组,仅在mount时执行

  const login = useCallback(async (username: string, password: string) => {
    try {
      const { access_token } = await authService.login({ username, password });
      localStorage.setItem('token', access_token);

      const userData = await authService.getCurrentUser();

      setUser(userData);
      localStorage.setItem('user', JSON.stringify(userData));

      // Navigation is handled by the Login component's observer on isAuthenticated
    } catch (error) {
      throw error;
    }
  }, []);

  const logout = useCallback(() => {
    localStorage.removeItem('token');
    localStorage.removeItem('user');
    setUser(null);
    // Use relative path for SPA redirect or consider navigate from hook
    // window.location.href reloads the page which is fine for logout to clear state
    window.location.href = '/login';
  }, []);

  return (
    <AuthContext.Provider value={{ user, isAuthenticated: !!user, login, logout, loading }}>
      {children}
    </AuthContext.Provider>
  );
};

export const useAuth = () => {
  const context = useContext(AuthContext);
  if (!context) {
    throw new Error('useAuth must be used within AuthProvider');
  }
  return context;
};
