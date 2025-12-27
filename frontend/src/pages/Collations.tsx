/** 校勘实践页面 - 文本对比工具 */
import React, { useState, useEffect, useRef, useCallback } from 'react';
import apiClient from '../lib/api';
import { Card } from '../components/ui/card';
import { Button } from '../components/ui/button';
import { GitCompare, Save, Eye, BookOpen, FileText, Layers, History, RotateCcw, X } from 'lucide-react';
import { ImageViewer } from '../components/ui/image-viewer';
import { useMediaQuery } from '../hooks/useMediaQuery';
import { useTouchGestures } from '../hooks/useTouchGestures';
import { useDebounce } from '../hooks/useDebounce';
import { useToast, ToastContainer } from '../components/ui/toast';
import { Skeleton } from '../components/ui/skeleton';
import { RichTextEditor } from '../components/ui/rich-text-editor';

interface DiffResult {
  type: 'equal' | 'delete' | 'insert' | 'replace';
  content: string;
  old_content?: string;
  new_content?: string;
}

interface TextCompareResponse {
  text1: { id: number; content: string; chapter?: string };
  text2: { id: number; content: string; chapter?: string };
  diffs: DiffResult[];
}

interface Document {
  id: number;
  title: string;
  author?: string;
  dynasty?: string;
}

interface Version {
  id: number;
  document_id: number;
  version_name: string;
  version_type?: string;
  era?: string;
  region?: string;
  image_url?: string;
  publisher?: string;
}

interface Text {
  id: number;
  document_id: number;
  chapter?: string;
  sentence_index?: number;
  content: string;
}

export const Collations: React.FC = () => {
  // 文档和版本选择
  const [documents, setDocuments] = useState<Document[]>([]);
  const [versions1, setVersions1] = useState<Version[]>([]);
  const [versions2, setVersions2] = useState<Version[]>([]);
  const [texts1, setTexts1] = useState<Text[]>([]);
  const [texts2, setTexts2] = useState<Text[]>([]);
  
  // 选择的值
  const [selectedDoc1, setSelectedDoc1] = useState<number | null>(null);
  const [selectedVersion1, setSelectedVersion1] = useState<number | null>(null);
  const [selectedText1, setSelectedText1] = useState<Text | null>(null);
  
  const [selectedDoc2, setSelectedDoc2] = useState<number | null>(null);
  const [selectedVersion2, setSelectedVersion2] = useState<number | null>(null);
  const [selectedText2, setSelectedText2] = useState<Text | null>(null);
  
  const [compareResult, setCompareResult] = useState<TextCompareResponse | null>(null);
  const [loading, setLoading] = useState(false);
  const [compareLevel, setCompareLevel] = useState<'char' | 'word'>('word');
  const [collationNote, setCollationNote] = useState('');
  const [highlightedText1, setHighlightedText1] = useState('');
  const [highlightedText2, setHighlightedText2] = useState('');
  
  // 响应式设计：移动端标签页
  const isMobile = useMediaQuery('(max-width: 768px)');
  const [activeTab, setActiveTab] = useState<'text1' | 'text2' | 'diff'>('text1');
  
  // Toast 通知
  const toast = useToast();
  
  // 手势操作
  const tabOrder: ('text1' | 'text2' | 'diff')[] = ['text1', 'text2', 'diff'];
  const currentIndex = tabOrder.indexOf(activeTab);
  
  const touchGestures = useTouchGestures({
    onSwipeLeft: () => {
      if (isMobile && currentIndex < tabOrder.length - 1) {
        setActiveTab(tabOrder[currentIndex + 1]);
      }
    },
    onSwipeRight: () => {
      if (isMobile && currentIndex > 0) {
        setActiveTab(tabOrder[currentIndex - 1]);
      }
    },
    onDoubleTap: () => {
      // 双击放大图像（如果有选中的图像）
      if (selectedImage) {
        // 这个功能已经在 ImageViewer 中实现了
      }
    },
  });
  
  // 图像查看器状态
  const [selectedImage, setSelectedImage] = useState<{
    url: string;
    title?: string;
    metadata?: Record<string, any>;
  } | null>(null);
  const [version1Data, setVersion1Data] = useState<Version | null>(null);
  const [version2Data, setVersion2Data] = useState<Version | null>(null);
  
  // 历史版本状态
  const [currentCollationRecordId, setCurrentCollationRecordId] = useState<string | null>(null);
  const [historyRecords, setHistoryRecords] = useState<Array<{
    id: string;
    content: string;
    version_number: number;
    created_at: string;
  }>>([]);
  const [showHistory, setShowHistory] = useState(false);
  
  // 同步滚动引用
  const text1ScrollRef = useRef<HTMLDivElement>(null);
  const text2ScrollRef = useRef<HTMLDivElement>(null);
  const isScrollingRef = useRef(false);
  
  // 防抖：搜索文本时的防抖处理（如果需要）
  const debouncedCollationNote = useDebounce(collationNote, 300);
  
  // 节流函数
  const throttle = useCallback((func: Function, delay: number) => {
    let timeoutId: NodeJS.Timeout | null = null;
    let lastExecTime = 0;
    return (...args: any[]) => {
      const currentTime = Date.now();
      if (currentTime - lastExecTime > delay) {
        func(...args);
        lastExecTime = currentTime;
      } else {
        if (timeoutId) clearTimeout(timeoutId);
        timeoutId = setTimeout(() => {
          func(...args);
          lastExecTime = Date.now();
        }, delay - (currentTime - lastExecTime));
      }
    };
  }, []);

  // 同步滚动处理
  const handleText1Scroll = useCallback(
    throttle((e: React.UIEvent<HTMLDivElement>) => {
      if (isScrollingRef.current) return;
      isScrollingRef.current = true;
      
      const target = e.currentTarget;
      if (text2ScrollRef.current) {
        const scrollRatio = target.scrollTop / (target.scrollHeight - target.clientHeight);
        text2ScrollRef.current.scrollTop = 
          scrollRatio * (text2ScrollRef.current.scrollHeight - text2ScrollRef.current.clientHeight);
      }
      
      setTimeout(() => {
        isScrollingRef.current = false;
      }, 50);
    }, 50),
    []
  );

  const handleText2Scroll = useCallback(
    throttle((e: React.UIEvent<HTMLDivElement>) => {
      if (isScrollingRef.current) return;
      isScrollingRef.current = true;
      
      const target = e.currentTarget;
      if (text1ScrollRef.current) {
        const scrollRatio = target.scrollTop / (target.scrollHeight - target.clientHeight);
        text1ScrollRef.current.scrollTop = 
          scrollRatio * (text1ScrollRef.current.scrollHeight - text1ScrollRef.current.clientHeight);
      }
      
      setTimeout(() => {
        isScrollingRef.current = false;
      }, 50);
    }, 50),
    []
  );

  const handleCompare = useCallback(async () => {
    if (!selectedText1 || !selectedText2) {
      toast.warning('请选择两个文本进行对比');
      return;
    }

    setLoading(true);
    setCompareResult(null);
    setCollationNote('');
    setHighlightedText1('');
    setHighlightedText2('');

    try {
      // 构建对比请求
      const comparisonData = {
        text1: selectedText1.content,
        text2: selectedText2.content,
        compareLevel: compareLevel,
        highlightDifferences: true
      };

      // 调用对比API
      const response = await apiClient.post('/collations/compare', comparisonData);
      
      if (response.data.success) {
        setCompareResult(response.data.data);
        
        // 高亮显示差异文本
        if (response.data.data.highlightedText1 && response.data.data.highlightedText2) {
          setHighlightedText1(response.data.data.highlightedText1);
          setHighlightedText2(response.data.data.highlightedText2);
        }
      } else {
        toast.error(response.data.message || '对比失败');
      }
    } catch (error: any) {
      console.error('校勘对比错误:', error);
      toast.error(error.response?.data?.message || '对比请求失败');
    } finally {
      setLoading(false);
    }
  }, [selectedText1, selectedText2, compareLevel]);

  // 加载文档列表
  useEffect(() => {
    const loadDocuments = async () => {
      try {
        const response = await apiClient.get('/documents/');
        setDocuments(response.data);
      } catch (error) {
        // Silent fail for loading documents
      }
    };
    loadDocuments();
  }, []);

  // 当选择文档1时，加载版本
  useEffect(() => {
    if (selectedDoc1) {
      const loadVersions = async () => {
        try {
          const response = await apiClient.get(`/versions/?document_id=${selectedDoc1}`);
          setVersions1(response.data);
        } catch (error) {
          // Silent fail for loading versions
        }
      };
      loadVersions();
      setSelectedVersion1(null);
      setSelectedText1(null);
    } else {
      setVersions1([]);
    }
  }, [selectedDoc1]);

  // 当选择版本1时，加载文本和版本信息
  useEffect(() => {
    if (selectedVersion1 && selectedDoc1) {
      const loadData = async () => {
        try {
          // 加载文本
          const textsResponse = await apiClient.get(`/texts/?document_id=${selectedDoc1}`);
          setTexts1(textsResponse.data);
          
          // 加载版本信息（包含图像URL）
          const versionResponse = await apiClient.get(`/versions/${selectedVersion1}`);
          setVersion1Data(versionResponse.data);
        } catch (error) {
          console.error('加载数据失败:', error);
        }
      };
      loadData();
      setSelectedText1(null);
    } else {
      setTexts1([]);
      setVersion1Data(null);
    }
  }, [selectedVersion1, selectedDoc1]);

  // 当选择文档2时，加载版本
  useEffect(() => {
    if (selectedDoc2) {
      const loadVersions = async () => {
        try {
          const response = await apiClient.get(`/versions/?document_id=${selectedDoc2}`);
          setVersions2(response.data);
        } catch (error) {
          // Silent fail for loading versions
        }
      };
      loadVersions();
      setSelectedVersion2(null);
      setSelectedText2(null);
    } else {
      setVersions2([]);
    }
  }, [selectedDoc2]);

  // 当选择版本2时，加载文本和版本信息
  useEffect(() => {
    if (selectedVersion2 && selectedDoc2) {
      const loadData = async () => {
        try {
          // 加载文本
          const textsResponse = await apiClient.get(`/texts/?document_id=${selectedDoc2}`);
          setTexts2(textsResponse.data);
          
          // 加载版本信息（包含图像URL）
          const versionResponse = await apiClient.get(`/versions/${selectedVersion2}`);
          setVersion2Data(versionResponse.data);
        } catch (error) {
          // Silent fail for loading data
        }
      };
      loadData();
      setSelectedText2(null);
    } else {
      setTexts2([]);
      setVersion2Data(null);
    }
  }, [selectedVersion2, selectedDoc2]);
  
  // 打开图像查看器
  const handleImageClick = (versionData: Version | null) => {
    if (versionData?.image_url) {
      setSelectedImage({
        url: versionData.image_url,
        title: versionData.version_name,
        metadata: {
          时代: versionData.era,
          地域: versionData.region,
          版本类型: versionData.version_type,
          出版机构: versionData.publisher,
        },
      });
    }
  };

  const handleSaveCollation = useCallback(async () => {

    setLoading(true);
    try {
      const response = await apiClient.post('/collations/compare', {
        text1_id: selectedText1,
        text2_id: selectedText2,
        compare_level: compareLevel
      });
      setCompareResult(response.data);
      toast.success('对比完成');
    } catch (error: any) {
      toast.error(error?.response?.data?.detail || '文本对比失败，请重试');
    } finally {
      setLoading(false);
    }
  }, [selectedText1, selectedText2, compareLevel, toast]);

  // 键盘快捷键
  // 键盘快捷键
  useEffect(() => {
    const handleKeyDown = (e: KeyboardEvent) => {
      const isMac = navigator.platform.toUpperCase().indexOf('MAC') >= 0;
      const modKey = isMac ? e.metaKey : e.ctrlKey;
      
      // Ctrl/Cmd + Enter: 执行对比
      if (modKey && e.key === 'Enter') {
        e.preventDefault();
        if (selectedText1 && selectedText2 && !loading) {
          handleCompare();
        }
      }
      
      // Ctrl/Cmd + S: 保存校勘记
      if (modKey && e.key === 's') {
        e.preventDefault();
        if (compareResult && collationNote.trim()) {
          handleSaveCollation();
        }
      }
      
      // Esc: 关闭弹窗或清除结果
      if (e.key === 'Escape') {
        // 可以在这里添加关闭弹窗的逻辑
      }
    };

    window.addEventListener('keydown', handleKeyDown);
    return () => {
      window.removeEventListener('keydown', handleKeyDown);
    };
  }, [selectedText1, selectedText2, loading, compareResult, collationNote, handleCompare, handleSaveCollation]);

  // 加载历史版本
  const loadHistory = async () => {
    if (!currentCollationRecordId) return;
    
    try {
      const response = await apiClient.get(`/collations/${currentCollationRecordId}/history`);
      setHistoryRecords(response.data);
      setShowHistory(true);
    } catch (error: any) {
      toast.error('加载历史版本失败');
    }
  };

  // 恢复历史版本
  const restoreHistory = async (historyId: string) => {
    if (!currentCollationRecordId) return;
    
    try {
      const response = await apiClient.post(`/collations/${currentCollationRecordId}/restore/${historyId}`);
      setCollationNote(response.data.content);
      toast.success('已恢复历史版本');
      setShowHistory(false);
      await loadHistory(); // 重新加载历史
    } catch (error: any) {
      toast.error('恢复历史版本失败');
    }
  };

  const renderDiffContent = (diffs: DiffResult[]) => {
    return diffs.map((diff, index) => {
      switch (diff.type) {
        case 'equal':
          return <span key={index} className="text-ink">{diff.content}</span>;
        case 'delete':
          return (
            <span key={index} className="text-vermillion line-through px-1 bg-vermillion/10">
              {diff.old_content}
            </span>
          );
        case 'insert':
          return (
            <span key={index} className="text-bamboo px-1 bg-bamboo/10">
              {diff.new_content}
            </span>
          );
        case 'replace':
          return (
            <span key={index}>
              <span className="text-vermillion line-through px-1 bg-vermillion/10">{diff.old_content}</span>
              <span className="mx-1 text-light-gray">→</span>
              <span className="text-bamboo px-1 bg-bamboo/10">{diff.new_content}</span>
            </span>
          );
        default:
          return null;
      }
    });
  };

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <h1 className="text-3xl font-bold font-serif-title text-ink">校勘实践</h1>
      </div>

      {/* 工具栏 - PC端横向 / 移动端浮动按钮 */}
      {/* PC端工具栏 */}
      <Card className="p-4 bg-white hidden lg:block">
        <div className="space-y-4">
          <div className="grid grid-cols-1 lg:grid-cols-2 gap-4">
            {/* 文本1选择 */}
            <div className="space-y-2">
              <label className="block text-sm font-medium text-ink mb-2 flex items-center gap-2">
                <BookOpen className="w-4 h-4" />
                文本1
              </label>
              <div className="grid grid-cols-3 gap-2">
                <select
                  value={selectedDoc1 || ''}
                  onChange={(e) => setSelectedDoc1(e.target.value ? parseInt(e.target.value) : null)}
                  className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary-500 bg-white text-ink"
                >
                  <option value="">选择文献</option>
                  {documents.map((doc) => (
                    <option key={doc.id} value={doc.id}>
                      {doc.title}
                    </option>
                  ))}
                </select>
                <select
                  value={selectedVersion1 || ''}
                  onChange={(e) => setSelectedVersion1(e.target.value ? parseInt(e.target.value) : null)}
                  disabled={!selectedDoc1}
                  className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary-500 bg-white text-ink disabled:bg-gray-100"
                >
                  <option value="">选择版本</option>
                  {versions1.map((version) => (
                    <option key={version.id} value={version.id}>
                      {version.version_name} {version.era ? `(${version.era})` : ''}
                    </option>
                  ))}
                </select>
                <select
                  value={selectedText1 || ''}
                  onChange={(e) => setSelectedText1(e.target.value ? parseInt(e.target.value) : null)}
                  disabled={!selectedVersion1}
                  className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary-500 bg-white text-ink disabled:bg-gray-100"
                >
                  <option value="">选择文本</option>
                  {texts1.map((text) => (
                    <option key={text.id} value={text.id}>
                      {text.chapter || '第' + text.id + '句'} {text.sentence_index ? `(${text.sentence_index})` : ''}
                    </option>
                  ))}
                </select>
              </div>
            </div>

            {/* 文本2选择 */}
            <div className="space-y-2">
              <label className="block text-sm font-medium text-ink mb-2 flex items-center gap-2">
                <BookOpen className="w-4 h-4" />
                文本2
              </label>
              <div className="grid grid-cols-3 gap-2">
                <select
                  value={selectedDoc2 || ''}
                  onChange={(e) => setSelectedDoc2(e.target.value ? parseInt(e.target.value) : null)}
                  className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary-500 bg-white text-ink"
                >
                  <option value="">选择文献</option>
                  {documents.map((doc) => (
                    <option key={doc.id} value={doc.id}>
                      {doc.title}
                    </option>
                  ))}
                </select>
                <select
                  value={selectedVersion2 || ''}
                  onChange={(e) => setSelectedVersion2(e.target.value ? parseInt(e.target.value) : null)}
                  disabled={!selectedDoc2}
                  className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary-500 bg-white text-ink disabled:bg-gray-100"
                >
                  <option value="">选择版本</option>
                  {versions2.map((version) => (
                    <option key={version.id} value={version.id}>
                      {version.version_name} {version.era ? `(${version.era})` : ''}
                    </option>
                  ))}
                </select>
                <select
                  value={selectedText2 || ''}
                  onChange={(e) => setSelectedText2(e.target.value ? parseInt(e.target.value) : null)}
                  disabled={!selectedVersion2}
                  className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary-500 bg-white text-ink disabled:bg-gray-100"
                >
                  <option value="">选择文本</option>
                  {texts2.map((text) => (
                    <option key={text.id} value={text.id}>
                      {text.chapter || '第' + text.id + '句'} {text.sentence_index ? `(${text.sentence_index})` : ''}
                    </option>
                  ))}
                </select>
              </div>
            </div>
          </div>

          <div className="flex flex-wrap gap-4 touch-gap items-center justify-between">
            <div className="min-w-[150px]">
              <label className="block text-sm font-medium text-ink mb-1">对比级别</label>
              <select
                value={compareLevel}
                onChange={(e) => setCompareLevel(e.target.value as 'char' | 'word')}
                className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary-500 bg-white text-ink"
              >
                <option value="word">词汇级</option>
                <option value="char">字符级</option>
              </select>
            </div>
            <Button 
              onClick={handleCompare} 
              disabled={loading || !selectedText1 || !selectedText2}
              className="min-h-[44px] min-w-[120px]"
            >
              {loading ? (
                <>
                  <div className="w-4 h-4 border-2 border-white border-t-transparent rounded-full animate-spin mr-2" />
                  对比中...
                </>
              ) : (
                <>
                  <GitCompare className="w-4 h-4 mr-2" />
                  开始对比
                </>
              )}
            </Button>
          </div>
        </div>
      </Card>

      {/* 移动端浮动工具栏 */}
      {isMobile && (
        <div className="lg:hidden fixed bottom-4 left-4 right-4 z-50 flex gap-2 touch-gap">
          <div className="flex-1 bg-white rounded-lg shadow-lg border border-gray-200 p-2 flex gap-2 touch-gap">
            <Button
              onClick={handleCompare}
              disabled={loading || !selectedText1 || !selectedText2}
              className="flex-1 min-touch-target"
            >
              <GitCompare className="w-5 h-5" />
            </Button>
            {compareResult && (
              <>
                <Button
                  onClick={handleSaveCollation}
                  disabled={!collationNote.trim()}
                  className="flex-1 min-touch-target"
                >
                  <Save className="w-5 h-5" />
                </Button>
                {version1Data?.image_url && (
                  <Button
                    variant="outline"
                    onClick={() => handleImageClick(version1Data)}
                    className="min-touch-target"
                  >
                    <Eye className="w-5 h-5" />
                  </Button>
                )}
              </>
            )}
          </div>
        </div>
      )}

      {/* 移动端选择器（显示在页面顶部，工具栏下方） */}
      {isMobile && (
        <Card className="p-4 bg-white lg:hidden mb-4">
          <div className="space-y-3">
            {/* 文本1选择 */}
            <div className="space-y-2">
              <label className="block text-sm font-medium text-ink">文本1</label>
              <div className="grid grid-cols-3 gap-2 touch-gap">
                <select
                  value={selectedDoc1 || ''}
                  onChange={(e) => setSelectedDoc1(e.target.value ? parseInt(e.target.value) : null)}
                  className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary-500 bg-white text-ink min-touch-target"
                >
                  <option value="">文献</option>
                  {documents.map((doc) => (
                    <option key={doc.id} value={doc.id}>
                      {doc.title}
                    </option>
                  ))}
                </select>
                <select
                  value={selectedVersion1 || ''}
                  onChange={(e) => setSelectedVersion1(e.target.value ? parseInt(e.target.value) : null)}
                  disabled={!selectedDoc1}
                  className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary-500 bg-white text-ink disabled:bg-gray-100 min-touch-target"
                >
                  <option value="">版本</option>
                  {versions1.map((version) => (
                    <option key={version.id} value={version.id}>
                      {version.version_name}
                    </option>
                  ))}
                </select>
                <select
                  value={selectedText1 || ''}
                  onChange={(e) => setSelectedText1(e.target.value ? parseInt(e.target.value) : null)}
                  disabled={!selectedVersion1}
                  className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary-500 bg-white text-ink disabled:bg-gray-100 min-touch-target"
                >
                  <option value="">文本</option>
                  {texts1.map((text) => (
                    <option key={text.id} value={text.id}>
                      {text.chapter || text.id}
                    </option>
                  ))}
                </select>
              </div>
            </div>

            {/* 文本2选择 */}
            <div className="space-y-2">
              <label className="block text-sm font-medium text-ink">文本2</label>
              <div className="grid grid-cols-3 gap-2 touch-gap">
                <select
                  value={selectedDoc2 || ''}
                  onChange={(e) => setSelectedDoc2(e.target.value ? parseInt(e.target.value) : null)}
                  className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary-500 bg-white text-ink min-touch-target"
                >
                  <option value="">文献</option>
                  {documents.map((doc) => (
                    <option key={doc.id} value={doc.id}>
                      {doc.title}
                    </option>
                  ))}
                </select>
                <select
                  value={selectedVersion2 || ''}
                  onChange={(e) => setSelectedVersion2(e.target.value ? parseInt(e.target.value) : null)}
                  disabled={!selectedDoc2}
                  className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary-500 bg-white text-ink disabled:bg-gray-100 min-touch-target"
                >
                  <option value="">版本</option>
                  {versions2.map((version) => (
                    <option key={version.id} value={version.id}>
                      {version.version_name}
                    </option>
                  ))}
                </select>
                <select
                  value={selectedText2 || ''}
                  onChange={(e) => setSelectedText2(e.target.value ? parseInt(e.target.value) : null)}
                  disabled={!selectedVersion2}
                  className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary-500 bg-white text-ink disabled:bg-gray-100 min-touch-target"
                >
                  <option value="">文本</option>
                  {texts2.map((text) => (
                    <option key={text.id} value={text.id}>
                      {text.chapter || text.id}
                    </option>
                  ))}
                </select>
              </div>
            </div>

            {/* 对比级别 */}
            <div>
              <label className="block text-sm font-medium text-ink mb-2">对比级别</label>
              <select
                value={compareLevel}
                onChange={(e) => setCompareLevel(e.target.value as 'char' | 'word')}
                className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary-500 bg-white text-ink min-touch-target"
              >
                <option value="word">词汇级</option>
                <option value="char">字符级</option>
              </select>
            </div>
          </div>
        </Card>
      )}

      {/* 对比结果 */}
      {compareResult && (
        <>
          {/* 移动端标签页导航 */}
          {isMobile && (
            <div 
              className="flex bg-white rounded-lg shadow-sm border border-gray-200 p-1 mb-4 sticky top-0 z-10"
              {...touchGestures}
            >
              <button
                onClick={() => setActiveTab('text1')}
                className={`flex-1 flex items-center justify-center gap-2 py-3 px-4 rounded-md transition-all min-touch-target touch-gap ${
                  activeTab === 'text1'
                    ? 'bg-primary text-white'
                    : 'text-ink hover:bg-gray-100 active:bg-gray-200'
                }`}
              >
                <FileText className="w-4 h-4" />
                <span>文本1</span>
              </button>
              <button
                onClick={() => setActiveTab('text2')}
                className={`flex-1 flex items-center justify-center gap-2 py-3 px-4 rounded-md transition-all min-touch-target touch-gap ${
                  activeTab === 'text2'
                    ? 'bg-primary text-white'
                    : 'text-ink hover:bg-gray-100 active:bg-gray-200'
                }`}
              >
                <FileText className="w-4 h-4" />
                <span>文本2</span>
              </button>
              <button
                onClick={() => setActiveTab('diff')}
                className={`flex-1 flex items-center justify-center gap-2 py-3 px-4 rounded-md transition-all min-touch-target touch-gap ${
                  activeTab === 'diff'
                    ? 'bg-primary text-white'
                    : 'text-ink hover:bg-gray-100 active:bg-gray-200'
                }`}
              >
                <Layers className="w-4 h-4" />
                <span>对比</span>
              </button>
            </div>
          )}

          {/* PC端三栏布局 / 移动端标签页内容 */}
          <div className={isMobile ? 'space-y-4' : 'grid grid-cols-1 lg:grid-cols-3 gap-6'}>
            {/* 原文 - PC端显示或移动端活动标签 */}
            {(isMobile ? activeTab === 'text1' : true) && (
              <Card className="p-4 bg-white">
                <div className="flex items-center justify-between mb-3">
                  <h3 className="font-semibold font-serif-title text-ink">文本1</h3>
                  {version1Data?.image_url && (
                    <Button
                      variant="ghost"
                      size="sm"
                      onClick={() => handleImageClick(version1Data)}
                      className="min-h-[44px]"
                    >
                      <Eye className="w-4 h-4 mr-2" />
                      <span className="hidden sm:inline">查看图像</span>
                      <Eye className="w-4 h-4 sm:hidden" />
                    </Button>
                  )}
                </div>
                <div 
                  ref={text1ScrollRef}
                  onScroll={handleText1Scroll}
                  className="bg-gray-50 p-4 rounded-lg min-h-[400px] max-h-[600px] overflow-y-auto scroll-smooth"
                >
                  <p className="text-ink font-sans-body whitespace-pre-wrap">{compareResult.text1.content}</p>
                </div>
              </Card>
            )}

            {/* 对比文本 - PC端显示或移动端活动标签 */}
            {(isMobile ? activeTab === 'text2' : true) && (
              <Card className="p-4 bg-white">
                <div className="flex items-center justify-between mb-3">
                  <h3 className="font-semibold font-serif-title text-ink">文本2</h3>
                  {version2Data?.image_url && (
                    <Button
                      variant="ghost"
                      size="sm"
                      onClick={() => handleImageClick(version2Data)}
                      className="min-h-[44px]"
                    >
                      <Eye className="w-4 h-4 mr-2" />
                      <span className="hidden sm:inline">查看图像</span>
                      <Eye className="w-4 h-4 sm:hidden" />
                    </Button>
                  )}
                </div>
                <div 
                  ref={text2ScrollRef}
                  onScroll={handleText2Scroll}
                  className="bg-gray-50 p-4 rounded-lg min-h-[400px] max-h-[600px] overflow-y-auto scroll-smooth"
                >
                  <p className="text-ink font-sans-body whitespace-pre-wrap">{compareResult.text2.content}</p>
                </div>
              </Card>
            )}

            {/* 差异高亮 & 校勘记 - PC端显示或移动端活动标签 */}
            {(isMobile ? activeTab === 'diff' : true) && (
              <Card className="p-4 bg-white">
                <h3 className="font-semibold font-serif-title text-ink mb-3">差异对比</h3>
                <div className="bg-gray-50 p-4 rounded-lg min-h-[300px] max-h-[400px] overflow-y-auto mb-4">
                  <div className="text-ink font-sans-body">
                    {renderDiffContent(compareResult.diffs)}
                  </div>
                </div>
                <div>
                  <div className="flex items-center justify-between mb-2">
                    <label className="block text-sm font-medium text-ink">校勘记</label>
                    {currentCollationRecordId && (
                      <Button
                        variant="ghost"
                        size="sm"
                        onClick={loadHistory}
                        className="min-h-[36px]"
                      >
                        <History className="w-4 h-4 mr-1" />
                        历史版本
                      </Button>
                    )}
                  </div>
                  <RichTextEditor
                    value={collationNote}
                    onChange={setCollationNote}
                    placeholder="输入校勘意见..."
                    className="w-full"
                  />
                  <div className="flex gap-2 mt-2">
                    <Button onClick={handleSaveCollation} className="flex-1 min-h-[44px]">
                      <Save className="w-4 h-4 mr-2" />
                      保存校勘记
                    </Button>
                  </div>
                </div>
              </Card>
            )}
          </div>
        </>
      )}

      {loading && (
        <Card className="p-6 bg-white">
          <div className="space-y-4">
            <Skeleton className="h-8 w-32" />
            <Skeleton className="h-64 w-full" />
            <div className="grid grid-cols-3 gap-4">
              <Skeleton className="h-32 w-full" />
              <Skeleton className="h-32 w-full" />
              <Skeleton className="h-32 w-full" />
            </div>
          </div>
        </Card>
      )}

      {!compareResult && !loading && (
        <Card className="p-12 text-center bg-white">
          <GitCompare className="w-16 h-16 text-light-gray mx-auto mb-4" />
          <p className="text-ink">请选择两个文本进行对比</p>
        </Card>
      )}

      {/* 图像查看器 */}
      {selectedImage && (
        <ImageViewer
          imageUrl={selectedImage.url}
          title={selectedImage.title}
          metadata={selectedImage.metadata}
          isOpen={!!selectedImage}
          onClose={() => setSelectedImage(null)}
        />
      )}

      {/* 历史版本对话框 */}
      {showHistory && (
        <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/50 p-4">
          <Card className="w-full max-w-2xl max-h-[80vh] bg-white overflow-hidden flex flex-col">
            <div className="flex items-center justify-between p-4 border-b border-gray-200">
              <h3 className="text-lg font-serif-title text-ink font-semibold">历史版本</h3>
              <Button
                variant="ghost"
                size="icon"
                onClick={() => setShowHistory(false)}
                className="min-h-[44px] min-w-[44px]"
              >
                <X className="w-5 h-5" />
              </Button>
            </div>
            <div className="flex-1 overflow-y-auto p-4 space-y-3">
              {historyRecords.length === 0 ? (
                <p className="text-center text-light-gray py-8">暂无历史版本</p>
              ) : (
                historyRecords.map((history) => (
                  <Card key={history.id} className="p-4 bg-gray-50">
                    <div className="flex items-start justify-between mb-2">
                      <div>
                        <span className="text-sm font-medium text-ink">版本 {history.version_number}</span>
                        <span className="text-xs text-light-gray ml-2">
                          {new Date(history.created_at).toLocaleString('zh-CN')}
                        </span>
                      </div>
                      <Button
                        variant="outline"
                        size="sm"
                        onClick={() => restoreHistory(history.id)}
                        className="min-h-[36px]"
                      >
                        <RotateCcw className="w-3 h-3 mr-1" />
                        恢复
                      </Button>
                    </div>
                    <div 
                      className="text-sm text-ink mt-2 p-2 bg-white rounded border border-gray-200"
                      dangerouslySetInnerHTML={{ __html: history.content }}
                    />
                  </Card>
                ))
              )}
            </div>
          </Card>
        </div>
      )}

      {/* Toast 通知容器 */}
      <ToastContainer toasts={toast.toasts} onRemove={toast.removeToast} />
    </div>
  );
};

