import React, { useState, useMemo, useCallback, useEffect } from 'react';
import { Link, Outlet, useNavigate, useLocation } from 'react-router-dom';
import { useAuth } from '../contexts/AuthContext';
import {
  BookOpen,
  LayoutDashboard,
  FileText,
  Users,
  GraduationCap,
  LogOut,
  Menu,
  X,
  GitCompare,
  Network,
  Bot,
  BarChart3,
  MessageSquare,
  Award
} from 'lucide-react';

const MenuItem = React.memo<{
  path: string;
  icon: React.ComponentType<{ className?: string }>;
  label: string;
  isActive: boolean;
  onClick: () => void;
}>(({ path, icon: Icon, label, isActive, onClick }) => (
  <Link
    to={path}
    onClick={onClick}
    className={`
      flex items-center gap-3 px-4 py-3 rounded-lg transition-all
      ${isActive
        ? 'bg-primary-50 text-primary-600 font-medium'
        : 'text-gray-700 hover:bg-gray-100'
      }
    `}
  >
    <Icon className="w-5 h-5" />
    <span>{label}</span>
  </Link>
));

MenuItem.displayName = 'MenuItem';

export const Layout: React.FC = () => {
  const { user, logout } = useAuth();
  const navigate = useNavigate();
  const location = useLocation();
  const [sidebarOpen, setSidebarOpen] = useState(false);

  const handleLogout = useCallback(() => {
    logout();
    navigate('/login');
  }, [logout, navigate]);

  const handleCloseSidebar = useCallback(() => {
    setSidebarOpen(false);
  }, []);

  const toggleSidebar = useCallback(() => {
    setSidebarOpen(prev => !prev);
  }, []);

  useEffect(() => {
    const timer = setInterval(() => {
      setCurrentTime(new Date());
    }, 60000);

    return () => {
      clearInterval(timer);
    };
  }, []);

  const [currentTime, setCurrentTime] = useState(new Date());

  const menuItems = useMemo(() => [
    { path: '/dashboard', icon: LayoutDashboard, label: '仪表盘' },
    { path: '/collations', icon: GitCompare, label: '校勘实践' },
    { path: '/knowledge-graph', icon: Network, label: '知识图谱工坊' },
    { path: '/ai-assistant', icon: Bot, label: 'AI智慧学伴' },
    { path: '/co-reading', icon: MessageSquare, label: '典籍共读空间' },
    { path: '/points', icon: Award, label: '墨香积分' },
    { path: '/analytics', icon: BarChart3, label: '学情分析', teacherOnly: true },
    { path: '/students', icon: GraduationCap, label: '学生管理', adminOnly: true },
    { path: '/courses', icon: BookOpen, label: '课程管理', adminOnly: true },
    { path: '/assignments', icon: FileText, label: '作业管理' },
    { path: '/documents', icon: BookOpen, label: '资源管理' },
    { path: '/users', icon: Users, label: '用户管理', adminOnly: true },
  ], []);

  const filteredMenuItems = useMemo(() => 
    menuItems.filter(item => {
      if (item.adminOnly && user?.role !== 'admin') return false;
      if (item.teacherOnly && !['admin', 'teacher'].includes(user?.role || '')) return false;
      return true;
    }),
    [menuItems, user?.role]
  );

  const formattedTime = useMemo(() => 
    currentTime.toLocaleTimeString('zh-CN', { hour: '2-digit', minute: '2-digit' }),
    [currentTime]
  );

  const userInitial = useMemo(() => 
    user?.username.charAt(0).toUpperCase(),
    [user?.username]
  );

  return (
    <div className="h-screen flex overflow-hidden bg-gray-50">
      <aside
        className={`
          fixed lg:static inset-y-0 left-0 z-50 w-64 bg-white border-r border-gray-200
          transform transition-transform duration-300 ease-in-out
          ${sidebarOpen ? 'translate-x-0' : '-translate-x-full lg:translate-x-0'}
          flex flex-col
        `}
      >
        <div className="flex flex-col h-full">
          <div className="flex items-center gap-3 p-6 border-b border-gray-200">
            <div className="flex items-center justify-center w-10 h-10 bg-primary-500 rounded-lg">
              <BookOpen className="w-6 h-6 text-white" />
            </div>
            <div>
              <h1 className="text-lg font-bold text-gray-800">文献学平台</h1>
              <p className="text-xs text-gray-500">v3.0</p>
            </div>
          </div>

          <nav className="flex-1 overflow-y-auto p-4 space-y-1">
            {filteredMenuItems.map((item) => (
              <MenuItem
                key={item.path}
                path={item.path}
                icon={item.icon}
                label={item.label}
                isActive={location.pathname === item.path}
                onClick={handleCloseSidebar}
              />
            ))}
          </nav>

          <div className="p-4 border-t border-gray-200">
            <div className="flex items-center gap-3 px-4 py-3 bg-gray-50 rounded-lg mb-2">
              <div className="w-10 h-10 bg-primary-500 rounded-full flex items-center justify-center text-white font-semibold">
                {userInitial}
              </div>
              <div className="flex-1 min-w-0">
                <p className="text-sm font-medium text-gray-800 truncate">{user?.username}</p>
                <p className="text-xs text-gray-500">{user?.role}</p>
              </div>
            </div>
            <button
              onClick={handleLogout}
              className="w-full flex items-center gap-3 px-4 py-3 text-red-600 hover:bg-red-50 rounded-lg transition-all"
            >
              <LogOut className="w-5 h-5" />
              <span>退出登录</span>
            </button>
          </div>
        </div>
      </aside>

      {sidebarOpen && (
        <div
          className="fixed inset-0 bg-black/50 z-40 lg:hidden"
          onClick={handleCloseSidebar}
        />
      )}

      <div className="flex-1 flex flex-col min-w-0 overflow-hidden">
        <header className="bg-white border-b border-gray-200 px-6 py-4">
          <div className="flex items-center justify-between">
            <button
              onClick={toggleSidebar}
              className="lg:hidden p-2 text-gray-600 hover:bg-gray-100 rounded-lg"
            >
              {sidebarOpen ? <X className="w-6 h-6" /> : <Menu className="w-6 h-6" />}
            </button>

            <div className="flex items-center gap-4">
              <div className="text-sm text-gray-600">
                {formattedTime}
              </div>
            </div>
          </div>
        </header>

        <main className="flex-1 overflow-hidden">
          <Outlet />
        </main>
      </div>
    </div>
  );
};
