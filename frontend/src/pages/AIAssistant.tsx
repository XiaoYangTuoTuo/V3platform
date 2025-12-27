import React, { useState, useRef } from 'react';
import { Send, Bot, User, Play, Pause, Volume2, BookOpen, Library, Search, List, FileText, HelpCircle, Sparkles } from 'lucide-react';
import { useAuth } from '@/contexts/AuthContext';
import { Button } from '@/components/ui/button';
import { Badge } from '@/components/ui/badge';
import { Avatar, AvatarFallback } from '@/components/ui/avatar';
import { cn } from '@/lib/utils';
import api from '@/lib/api';

interface Message {
  id: string;
  role: 'user' | 'assistant';
  content: string;
  timestamp: Date;
}

interface AudioItem {
  id: string;
  title: string;
  author: string;
  duration: string;
  url: string;
  cover?: string;
}

const SUGGESTED_QUESTIONS = [
  { id: '1', question: '什么是校勘学？', icon: BookOpen, category: '基础概念' },
  { id: '2', question: '如何鉴别版本？', icon: Search, category: '版本学' },
  { id: '3', question: '目录学的作用', icon: List, category: '目录学' },
  { id: '4', question: '古籍装帧形式有哪些？', icon: FileText, category: '版本学' },
  { id: '5', question: '怎样阅读古籍竖排本？', icon: Library, category: '阅读方法' },
  { id: '6', question: '帮我解释这个校勘记', icon: HelpCircle, category: '实践问题' },
];

const AUDIO_LIST: AudioItem[] = [
  { id: '1', title: '《论语·学而第一》', author: '孔子', duration: '5:30', url: '/audio/lunyu.mp3' },
  { id: '2', title: '《孟子·梁惠王上》', author: '孟子', duration: '4:45', url: '/audio/mengzi.mp3' },
  { id: '3', title: '《诗经·关雎》', author: '佚名', duration: '3:20', url: '/audio/shijing.mp3' },
  { id: '4', title: '《庄子·逍遥游》', author: '庄子', duration: '6:15', url: '/audio/zhuangzi.mp3' },
];

const INITIAL_MESSAGE: Message = {
  id: 'init-1',
  role: 'assistant',
  content: '你好！我是你的文献学智慧学伴。关于校勘、版本 or 目录学有什么不懂的，随时问我哦！我可以帮你解答学术问题，推荐学习方法，或者讲解古籍阅读技巧。',
  timestamp: new Date(),
};

interface MessageBubbleProps {
  message: Message;
  isTyping?: boolean;
}

const MessageBubble: React.FC<MessageBubbleProps> = ({ message, isTyping }) => {
  const isUser = message.role === 'user';

  return (
    <div className={cn(
      "flex gap-3",
      isUser ? "flex-row-reverse" : "flex-row"
    )}>
      <Avatar className="w-8 h-8 flex-shrink-0">
        <AvatarFallback className={isUser ? "bg-indigo-600" : "bg-gradient-to-br from-indigo-500 to-purple-600"}>
          {isUser ? (
            <User className="w-4 h-4 text-white" />
          ) : (
            <Bot className="w-4 h-4 text-white" />
          )}
        </AvatarFallback>
      </Avatar>

      <div className={cn(
        "max-w-[70%] rounded-2xl px-4 py-3 shadow-sm relative",
        isUser
          ? "bg-indigo-600 text-white rounded-tr-sm"
          : "bg-white border border-indigo-100 text-gray-800 rounded-tl-sm"
      )}>
        {isTyping && (
          <div className="flex gap-1 py-1">
            <span className="w-2 h-2 bg-gray-400 rounded-full animate-bounce" style={{ animationDelay: '0ms' }}></span>
            <span className="w-2 h-2 bg-gray-400 rounded-full animate-bounce" style={{ animationDelay: '150ms' }}></span>
            <span className="w-2 h-2 bg-gray-400 rounded-full animate-bounce" style={{ animationDelay: '300ms' }}></span>
          </div>
        )}
        <p className={cn("text-sm leading-relaxed whitespace-pre-wrap", isTyping && message.content === "" ? "invisible" : "")}>
          {message.content}
        </p>
        <p className={cn(
          "text-xs mt-1",
          isUser ? "text-indigo-200" : "text-gray-400"
        )}>
          {message.timestamp.toLocaleTimeString('zh-CN', { hour: '2-digit', minute: '2-digit' })}
        </p>
      </div>
    </div>
  );
}

export const AIAssistant: React.FC = () => {
  const { user } = useAuth();
  const [messages, setMessages] = useState<Message[]>([INITIAL_MESSAGE]);
  const [inputValue, setInputValue] = useState('');
  const [isTyping, setIsTyping] = useState(false);
  const [typingText, setTypingText] = useState('');
  const [currentAudio, setCurrentAudio] = useState<AudioItem | null>(null);
  const [isPlaying, setIsPlaying] = useState(false);
  const audioRef = useRef<HTMLAudioElement>(null);
  const inputRef = useRef<HTMLInputElement>(null);
  const scrollContainerRef = useRef<HTMLDivElement>(null);
  const messagesEndRef = useRef<HTMLDivElement>(null);

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  };

  React.useEffect(() => {
    scrollToBottom();
  }, [messages, typingText]);

  const simulateAIResponse = (userMessage: string): string => {
    const lowerMessage = userMessage.toLowerCase();

    if (lowerMessage.includes('校勘')) {
      return '关于校勘，建议你先对比底本和对校本的异同。如果发现字形相似但意义不同的字，可以查阅《康熙字典》或《说文解字》。校勘学是一门研究古籍版本异同、订正文字错误的学问，是文献学的重要分支。';
    } else if (lowerMessage.includes('版本') || lowerMessage.includes('鉴别')) {
      return '版本鉴别主要看牌记、字体、避讳字等特征。你可以去知识图谱工坊看看这个书的版本源流图。不同朝代的刻书风格有显著差异，比如宋版字迹端庄，元版粗犷，明版多变，清版工整。';
    } else if (lowerMessage.includes('目录') || lowerMessage.includes('分类')) {
      return '目录学是研究图书分类、编目和目录编制方法的学科。传统目录学以"辨章学术，考镜源流"为核心。四大目录学家（刘向、刘歆、荀勖、李充）的贡献尤为突出。';
    } else if (lowerMessage.includes('装帧') || lowerMessage.includes('装订')) {
      return '古籍装帧形式主要有：卷轴装、经折装、蝴蝶装、线装等。其中线装书是明清时期最流行的装帧形式，也是现代古籍修复的主要对象。';
    } else if (lowerMessage.includes('竖排') || lowerMessage.includes('阅读')) {
      return '阅读古籍竖排本时，建议从右向左、从上到下阅读。古籍中的避讳字、异体字需要特别注意。可以借助工具书如《古汉语字典》、《王力古汉语字典》来理解生僻字词。';
    } else if (lowerMessage.includes('谢谢') || lowerMessage.includes('感谢')) {
      return '不客气！很高兴能帮到你。如果还有其他关于文献学的问题，随时可以问我哦！';
    } else {
      return '这是一个很好的问题！作为AI学伴，我建议你先回顾一下相关章节的导读。或者你可以尝试在校勘实践中找找灵感。如果需要更详细的解答，可以具体描述你的疑问。';
    }
  };

  const handleSend = async () => {
    if (!inputValue.trim() || isTyping) return;

    const userMessage: Message = {
      id: `msg-${Date.now()}`,
      role: 'user',
      content: inputValue.trim(),
      timestamp: new Date(),
    };

    setMessages(prev => [...prev, userMessage]);
    setInputValue('');
    setIsTyping(true);
    setTypingText('');

    try {
      // 将对话历史转换为API需要的格式，包含刚发送的用户消息
      const historyData = [...messages, userMessage].map(msg => ({
        role: msg.role,
        content: msg.content
      }));

      // 使用POST请求和请求体发送数据，避免URL长度限制
      const response = await fetch(`/api/v1/chat/stream`, {
        method: 'POST',
        headers: {
          'Authorization': `Bearer ${localStorage.getItem('token') || ''}`,
          'Content-Type': 'application/json'
        },
        body: JSON.stringify({
          message: inputValue.trim(),
          history: historyData
        })
      });

      if (!response.ok) {
        throw new Error('API请求失败');
      }

      const reader = response.body?.getReader();
      if (!reader) {
        throw new Error('无法获取响应流');
      }

      const decoder = new TextDecoder();
      let assistantResponse = '';
      let buffer = ''; // 用于存储不完整的SSE事件
      let isStreamDone = false; // 标记整个流是否完成
      let currentDataEvent = ''; // 用于存储当前data事件的完整内容

      while (true) {
        const { done, value } = await reader.read();
        if (done) {
          console.log('Stream done');
          break;
        }

        // 使用stream模式解码，处理多字节字符边界
        const chunk = decoder.decode(value, { stream: true });
        console.log('Received chunk:', JSON.stringify(chunk));
        buffer += chunk;

        // 按行分割，处理SSE格式
        const lines = buffer.split('\n');
        buffer = ''; // 清空缓冲区

        for (let i = 0; i < lines.length; i++) {
          const line = lines[i];
          const trimmedLine = line.trim();
          
          if (trimmedLine.startsWith('data:')) {
            // 处理新的data行，先保存当前可能存在的data事件
            console.log('Processing data line:', JSON.stringify(line));
            if (currentDataEvent) {
              try {
                const parsed = JSON.parse(currentDataEvent);
                if (parsed.content) {
                  console.log('Appending content:', JSON.stringify(parsed.content));
                  assistantResponse += parsed.content;
                  setTypingText(assistantResponse);
                }
                if (parsed.done) {
                  console.log('Stream done signal received');
                  isStreamDone = true;
                  break;
                }
              } catch (e) {
                // 解析错误，可能是不完整的JSON，将当前data事件与新的data行合并
                console.log('Parsing error, merging data lines');
                currentDataEvent = currentDataEvent + ' ' + line.slice(5).trim();
              }
            } else {
              // 开始新的data事件
              currentDataEvent = line.slice(5).trim();
              console.log('New data event started:', JSON.stringify(currentDataEvent));
            }
          } else if (trimmedLine === '') {
            // 空行表示当前事件结束，处理完整的data事件
            console.log('Empty line detected, processing complete data event');
            if (currentDataEvent) {
              try {
                console.log('Processing complete data event:', JSON.stringify(currentDataEvent));
                if (currentDataEvent === '[DONE]') {
                  console.log('Stream done signal received');
                  isStreamDone = true;
                  break;
                }
                const parsed = JSON.parse(currentDataEvent);
                if (parsed.content) {
                  console.log('Appending content:', JSON.stringify(parsed.content));
                  assistantResponse += parsed.content;
                  setTypingText(assistantResponse);
                }
                if (parsed.done) {
                  console.log('Stream done signal received');
                  isStreamDone = true;
                  break;
                }
              } catch (e) {
                // 解析错误，可能是不完整的JSON，将其放回缓冲区
                console.log('Parsing error, putting back to buffer');
                buffer = currentDataEvent + '\n' + lines.slice(i + 1).join('\n');
              }
              currentDataEvent = ''; // 重置当前data事件
            }
          } else {
            // 非data行且非空行，可能是事件类型等，暂时忽略
            continue;
          }
        }

        // 如果循环结束后还有未处理的当前data事件，将其放回缓冲区
        if (currentDataEvent) {
          buffer = currentDataEvent + '\n' + buffer;
          currentDataEvent = '';
        }

        if (isStreamDone) {
          break;
        }
      }

      // 处理可能剩余的缓冲区内容
      if (buffer) {
        try {
          const lines = buffer.split('\n');
          let remainingDataEvent = '';
          
          for (const line of lines) {
            const trimmedLine = line.trim();
            if (trimmedLine.startsWith('data:')) {
              if (remainingDataEvent) {
                // 处理之前的data事件
                try {
                  const parsed = JSON.parse(remainingDataEvent);
                  if (parsed.content) {
                    assistantResponse += parsed.content;
                    setTypingText(assistantResponse);
                  }
                  if (parsed.done) {
                    console.log('Done signal found in remaining buffer');
                    isStreamDone = true;
                    break;
                  }
                } catch (parseError) {
                  console.error('解析剩余data事件失败:', parseError);
                }
              }
              remainingDataEvent = trimmedLine.slice(5).trim();
            } else if (trimmedLine === '') {
              // 空行表示事件结束
              if (remainingDataEvent) {
                try {
                  const parsed = JSON.parse(remainingDataEvent);
                  if (parsed.content) {
                    assistantResponse += parsed.content;
                    setTypingText(assistantResponse);
                  }
                  if (parsed.done) {
                    console.log('Done signal found in remaining buffer');
                    isStreamDone = true;
                    break;
                  }
                } catch (parseError) {
                  console.error('解析剩余data事件失败:', parseError);
                }
              }
              remainingDataEvent = '';
            } else if (remainingDataEvent) {
              // 多行data事件的续行
              remainingDataEvent += ' ' + trimmedLine;
            }
          }
          
          // 处理最后一个data事件
          if (remainingDataEvent && remainingDataEvent !== '[DONE]' && !isStreamDone) {
            try {
              const parsed = JSON.parse(remainingDataEvent);
              if (parsed.content) {
                assistantResponse += parsed.content;
                setTypingText(assistantResponse);
              }
              if (parsed.done) {
                console.log('Done signal found in final data event');
              }
            } catch (parseError) {
              console.error('解析最后一个data事件失败:', parseError);
            }
          }
        } catch (e) {
          console.error('处理剩余缓冲区失败:', e);
        }
      }

      // 确保完成所有解码操作
      decoder.decode();

      setIsTyping(false);
      const assistantMessage: Message = {
        id: `msg-ai-${Date.now()}`,
        role: 'assistant',
        content: assistantResponse,
        timestamp: new Date(),
      };
      setMessages(prev => [...prev, assistantMessage]);
      setTypingText('');
    } catch (error) {
      console.error('AI响应错误:', error);
      setIsTyping(false);
      // 如果API调用失败，回退到模拟响应
      const fallbackResponse = simulateAIResponse(inputValue.trim());
      const assistantMessage: Message = {
        id: `msg-ai-${Date.now()}`,
        role: 'assistant',
        content: fallbackResponse,
        timestamp: new Date(),
      };
      setMessages(prev => [...prev, assistantMessage]);
      setTypingText('');
    }
  };

  const handleQuickQuestion = (question: string) => {
    setInputValue(question);
    inputRef.current?.focus({ preventScroll: true });
  };

  const handleAudioPlay = (audio: AudioItem) => {
    if (currentAudio?.id === audio.id) {
      if (isPlaying) {
        audioRef.current?.pause();
        setIsPlaying(false);
      } else {
        audioRef.current?.play();
        setIsPlaying(true);
      }
    } else {
      setCurrentAudio(audio);
      setIsPlaying(true);
    }
  };

  return (
    <div className="flex h-full min-h-0 bg-gradient-to-br from-indigo-50 via-white to-indigo-50">
      <audio ref={audioRef} src={currentAudio?.url} onEnded={() => setIsPlaying(false)} />

      <div className="flex-1 flex flex-col min-w-0">
        <style>{`
          .ai-chat-scroll {
            overscroll-behavior: none;
          }
        `}</style>
        <div className="flex flex-col h-full min-h-0">
          <div className="flex-none p-4 border-b bg-white/80 backdrop-blur-sm">
            <div className="flex items-center gap-3">
              <div className="w-10 h-10 rounded-xl bg-gradient-to-br from-indigo-500 to-purple-600 flex items-center justify-center flex-shrink-0">
                <Sparkles className="w-5 h-5 text-white" />
              </div>
              <div className="min-w-0">
                <h1 className="text-xl font-bold text-gray-800 truncate">AI智慧学伴</h1>
                <p className="text-sm text-gray-500 truncate">基于智谱AI的专业文献学问答助手</p>
              </div>
              <Badge variant="secondary" className="flex-shrink-0 bg-green-100 text-green-700">
                <span className="w-2 h-2 rounded-full bg-green-500 mr-1 animate-pulse"></span>
                在线
              </Badge>
            </div>
          </div>

          <div className="flex-1 overflow-hidden flex flex-col min-h-0">
            <div
              ref={scrollContainerRef}
              className="flex-1 overflow-y-auto px-4 ai-chat-scroll"
            >
              <div className="space-y-6 py-4">
                {messages.map((message) => (
                  <MessageBubble key={message.id} message={message} />
                ))}

                {isTyping && (
                  <MessageBubble
                    message={{
                      id: 'typing',
                      role: 'assistant',
                      content: typingText,
                      timestamp: new Date()
                    }}
                    isTyping={true}
                  />
                )}
                <div ref={messagesEndRef} className="h-4 flex-shrink-0" />
              </div>
            </div>
          </div>

          <div className="flex-none p-4 border-t bg-white/80 backdrop-blur-sm">
            <div className="mb-3">
              <p className="text-xs font-medium text-gray-500 mb-2">💡 快捷问题</p>
              <div className="flex flex-wrap gap-2">
                {SUGGESTED_QUESTIONS.map((q) => (
                  <button
                    key={q.id}
                    onClick={() => handleQuickQuestion(q.question)}
                    className="flex items-center gap-1.5 px-3 py-1.5 bg-white border border-indigo-200 rounded-full text-sm text-indigo-700 hover:bg-indigo-50 hover:border-indigo-300 transition-all shadow-sm"
                  >
                    <q.icon className="w-3.5 h-3.5" />
                    {q.question}
                  </button>
                ))}
              </div>
            </div>

            <div className="flex gap-2">
              <input
                ref={inputRef}
                name="chat-input"
                type="text"
                value={inputValue}
                onChange={(e) => setInputValue(e.target.value)}
                onKeyDown={(e) => e.key === 'Enter' && handleSend()}
                placeholder="输入你的问题..."
                disabled={isTyping}
                className="flex-1 px-4 py-3 bg-white border border-indigo-200 rounded-xl focus:outline-none focus:ring-2 focus:ring-indigo-500 focus:border-transparent disabled:opacity-50"
              />
              <Button
                onClick={handleSend}
                disabled={!inputValue.trim() || isTyping}
                className="px-6 bg-indigo-600 hover:bg-indigo-700 rounded-xl"
              >
                <Send className="w-5 h-5" />
              </Button>
            </div>
          </div>
        </div>
      </div>

      <div className="w-80 border-l bg-white/80 backdrop-blur-sm p-4 hidden lg:block overflow-y-auto">
        <div className="space-y-6">
          <div>
            <div className="flex items-center gap-2 mb-4">
              <Volume2 className="w-5 h-5 text-indigo-600" />
              <h2 className="text-lg font-semibold text-gray-800">古韵听书</h2>
            </div>
            <p className="text-sm text-gray-500 mb-4">精选经典文献诵读，感受传统文化魅力</p>
          </div>

          <div className="space-y-3">
            {AUDIO_LIST.map((audio) => (
              <div
                key={audio.id}
                className={cn(
                  "p-3 rounded-lg border transition-all cursor-pointer",
                  currentAudio?.id === audio.id
                    ? "border-indigo-500 bg-indigo-50 shadow-md"
                    : "border-gray-200 hover:border-indigo-300 hover:bg-gray-50"
                )}
                onClick={() => handleAudioPlay(audio)}
              >
                <div className="flex items-center gap-3">
                  <div className="w-10 h-10 rounded-full bg-indigo-600 flex items-center justify-center flex-shrink-0">
                    {currentAudio?.id === audio.id && isPlaying ? (
                      <Pause className="w-4 h-4 text-white" />
                    ) : (
                      <Play className="w-4 h-4 text-white ml-0.5" />
                    )}
                  </div>
                  <div className="flex-1 min-w-0">
                    <h4 className="font-medium text-gray-800 truncate">{audio.title}</h4>
                    <p className="text-sm text-gray-500">{audio.duration}</p>
                  </div>
                </div>
              </div>
            ))}
          </div>

          <div className="mt-8 p-4 bg-gradient-to-br from-amber-50 to-orange-50 rounded-xl border border-amber-200">
            <h3 className="font-medium text-amber-800 mb-2">📚 阅读推荐</h3>
            <p className="text-sm text-amber-700">
              《古籍版本鉴定》——学习版本鉴别的入门必读
            </p>
          </div>
        </div>
      </div>
    </div>
  );
};

export default AIAssistant;
