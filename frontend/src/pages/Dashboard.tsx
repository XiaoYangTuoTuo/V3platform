import React, { useEffect, useState, useMemo, useCallback } from 'react';
import { useAuth } from '../contexts/AuthContext';
import { BookOpen, Users, FileText, TrendingUp } from 'lucide-react';

interface Stats {
  totalDocuments: number;
  totalTexts: number;
  totalUsers: number;
  totalCollations: number;
}

// 使用React.memo优化StatCard组件
const StatCard = React.memo<{
  title: string;
  value: number;
  icon: React.ComponentType<{ className?: string }>;
  color: string;
  trend: string;
  loading: boolean;
}>(({ title, value, icon: Icon, color, trend, loading }) => (
  <div className="bg-white rounded-xl p-6 shadow-sm hover:shadow-md transition-shadow border border-gray-100">
    <div className="flex items-center justify-between mb-4">
      <div className={`${color} p-3 rounded-lg`}>
        <Icon className="w-6 h-6 text-white" />
      </div>
      <span className="text-sm font-medium text-green-600">{trend}</span>
    </div>
    <h3 className="text-gray-600 text-sm font-medium">{title}</h3>
    <p className="text-3xl font-bold text-gray-800 mt-1">
      {loading ? '...' : value.toLocaleString()}
    </p>
  </div>
));

StatCard.displayName = 'StatCard';

export const Dashboard: React.FC = () => {
  const { user } = useAuth();
  const [stats, setStats] = useState<Stats>({
    totalDocuments: 0,
    totalTexts: 0,
    totalUsers: 0,
    totalCollations: 0,
  });
  const [loading, setLoading] = useState(true);

  const loadStats = useCallback(async () => {
    setLoading(true);

    // Use static demo data for now to avoid auth issues
    // In production, these would be API calls to your backend
    setTimeout(() => {
      setStats({
        totalDocuments: 156,
        totalTexts: 1250,
        totalUsers: 3,
        totalCollations: 320,
      });
      setLoading(false);
    }, 500);
  }, []); // 稳定的回调,无外部依赖

  useEffect(() => {
    loadStats();
  }, [loadStats]); // 正确的依赖

  // 使用useMemo缓存statCards配置
  const statCards = useMemo(() => [
    {
      title: '文献总数',
      value: stats.totalDocuments,
      icon: BookOpen,
      color: 'bg-blue-500',
      trend: '+12%',
    },
    {
      title: '文本条目',
      value: stats.totalTexts,
      icon: FileText,
      color: 'bg-green-500',
      trend: '+8%',
    },
    {
      title: '用户数量',
      value: stats.totalUsers,
      icon: Users,
      color: 'bg-purple-500',
      trend: '+5%',
    },
    {
      title: '校勘记录',
      value: stats.totalCollations,
      icon: TrendingUp,
      color: 'bg-orange-500',
      trend: '+24%',
    },
  ], [stats]); // 仅在stats变化时重新计算

  // 使用useMemo缓存格式化的日期
  const formattedDate = useMemo(() => 
    new Date().toLocaleDateString('zh-CN', { 
      year: 'numeric', 
      month: 'long', 
      day: 'numeric' 
    }), 
  []);

  return (
    <div className="space-y-6">
      {/* 欢迎横幅 */}
      <div className="bg-gradient-to-r from-primary-500 to-blue-600 rounded-xl p-8 text-white">
        <h1 className="text-3xl font-bold mb-2">欢迎回来, {user?.username}!</h1>
        <p className="text-blue-100">今天是 {formattedDate}</p>
      </div>

      {/* 统计卡片 */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
        {statCards.map((card, index) => (
          <StatCard key={index} {...card} loading={loading} />
        ))}
      </div>

      {/* 快速操作 */}
      <div className="bg-white rounded-xl p-6 shadow-sm border border-gray-100">
        <h2 className="text-lg font-bold text-gray-800 mb-4">快速操作</h2>
        <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
          <button className="p-4 border-2 border-dashed border-gray-300 rounded-lg hover:border-primary-500 hover:bg-primary-50 transition-all text-left">
            <BookOpen className="w-8 h-8 text-primary-500 mb-2" />
            <h3 className="font-semibold text-gray-800">浏览文献</h3>
            <p className="text-sm text-gray-500 mt-1">查看和搜索文献资源</p>
          </button>

          <button className="p-4 border-2 border-dashed border-gray-300 rounded-lg hover:border-primary-500 hover:bg-primary-50 transition-all text-left">
            <FileText className="w-8 h-8 text-primary-500 mb-2" />
            <h3 className="font-semibold text-gray-800">我的批注</h3>
            <p className="text-sm text-gray-500 mt-1">管理校勘记录</p>
          </button>

          <button className="p-4 border-2 border-dashed border-gray-300 rounded-lg hover:border-primary-500 hover:bg-primary-50 transition-all text-left">
            <Users className="w-8 h-8 text-primary-500 mb-2" />
            <h3 className="font-semibold text-gray-800">用户管理</h3>
            <p className="text-sm text-gray-500 mt-1">查看和管理用户</p>
          </button>
        </div>
      </div>
    </div>
  );
};
