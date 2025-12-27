import React, { useState, useRef, useEffect } from 'react';
import { X, ZoomIn, ZoomOut, RotateCw } from 'lucide-react';
import { Button } from './button';

interface ImageViewerProps {
  imageUrl: string;
  title?: string;
  metadata?: Record<string, any>;
  isOpen: boolean;
  onClose: () => void;
}

export const ImageViewer: React.FC<ImageViewerProps> = ({
  imageUrl,
  title,
  metadata,
  isOpen,
  onClose,
}) => {
  const [scale, setScale] = useState(1);
  const [position, setPosition] = useState({ x: 0, y: 0 });
  const [isDragging, setIsDragging] = useState(false);
  const [dragStart, setDragStart] = useState({ x: 0, y: 0 });
  const imageRef = useRef<HTMLImageElement>(null);
  const containerRef = useRef<HTMLDivElement>(null);
  const [imageLoaded, setImageLoaded] = useState(false);

  useEffect(() => {
    setImageLoaded(false);
  }, [imageUrl]);

  // 重置缩放和位置
  const resetView = () => {
    setScale(1);
    setPosition({ x: 0, y: 0 });
  };

  // 缩放功能
  const zoomIn = () => {
    setScale((prev) => Math.min(prev + 0.25, 5));
  };

  const zoomOut = () => {
    setScale((prev) => Math.max(prev - 0.25, 0.5));
  };

  // 双击放大
  const handleDoubleClick = () => {
    if (scale === 1) {
      setScale(2);
    } else {
      resetView();
    }
  };

  // 鼠标拖拽
  const handleMouseDown = (e: React.MouseEvent) => {
    if (scale > 1) {
      setIsDragging(true);
      setDragStart({
        x: e.clientX - position.x,
        y: e.clientY - position.y,
      });
    }
  };

  const handleMouseMove = (e: React.MouseEvent) => {
    if (isDragging && scale > 1) {
      setPosition({
        x: e.clientX - dragStart.x,
        y: e.clientY - dragStart.y,
      });
    }
  };

  const handleMouseUp = () => {
    setIsDragging(false);
  };

  // 触摸手势（移动端）
  const handleTouchStart = (e: React.TouchEvent) => {
    if (e.touches.length === 2) {
      // 双指捏合
      const touch1 = e.touches[0];
      const touch2 = e.touches[1];
      const distance = Math.hypot(
        touch2.clientX - touch1.clientX,
        touch2.clientY - touch1.clientY
      );
      (e.currentTarget as any).initialDistance = distance;
      (e.currentTarget as any).initialScale = scale;
    }
  };

  const handleTouchMove = (e: React.TouchEvent) => {
    if (e.touches.length === 2) {
      const touch1 = e.touches[0];
      const touch2 = e.touches[1];
      const distance = Math.hypot(
        touch2.clientX - touch1.clientX,
        touch2.clientY - touch1.clientY
      );
      const initialDistance = (e.currentTarget as any).initialDistance;
      const initialScale = (e.currentTarget as any).initialScale;
      
      if (initialDistance) {
        const newScale = (distance / initialDistance) * initialScale;
        setScale(Math.max(0.5, Math.min(5, newScale)));
      }
    }
  };

  // 关闭时重置
  useEffect(() => {
    if (!isOpen) {
      resetView();
    }
  }, [isOpen]);

  if (!isOpen) return null;

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/80 p-4">
        <div className="relative w-full h-full max-w-7xl max-h-[90vh] bg-white rounded-lg overflow-hidden">
          {/* 工具栏 */}
          <div className="absolute top-4 right-4 z-10 flex gap-2">
            <Button
              variant="secondary"
              size="icon"
              onClick={zoomOut}
              className="bg-white/90 hover:bg-white min-h-[44px] min-w-[44px]"
              title="缩小"
            >
              <ZoomOut className="w-5 h-5" />
            </Button>
            <Button
              variant="secondary"
              size="icon"
              onClick={zoomIn}
              className="bg-white/90 hover:bg-white min-h-[44px] min-w-[44px]"
              title="放大"
            >
              <ZoomIn className="w-5 h-5" />
            </Button>
            <Button
              variant="secondary"
              size="icon"
              onClick={resetView}
              className="bg-white/90 hover:bg-white min-h-[44px] min-w-[44px]"
              title="重置"
            >
              <RotateCw className="w-5 h-5" />
            </Button>
            <Button
              variant="secondary"
              size="icon"
              onClick={onClose}
              className="bg-white/90 hover:bg-white min-h-[44px] min-w-[44px]"
              title="关闭"
            >
              <X className="w-5 h-5" />
            </Button>
          </div>

          {/* 标题 */}
          {title && (
            <div className="absolute top-4 left-4 z-10 bg-white/90 px-4 py-2 rounded-lg">
              <h3 className="font-serif-title text-ink font-semibold">{title}</h3>
            </div>
          )}

          {/* 图像容器 */}
          <div
            ref={containerRef}
            className="w-full h-full overflow-hidden relative cursor-move"
            onMouseDown={handleMouseDown}
            onMouseMove={handleMouseMove}
            onMouseUp={handleMouseUp}
            onMouseLeave={handleMouseUp}
            onTouchStart={handleTouchStart}
            onTouchMove={handleTouchMove}
            onDoubleClick={handleDoubleClick}
          >
            {!imageLoaded && (
              <div className="absolute inset-0 flex items-center justify-center">
                <div className="w-12 h-12 border-4 border-primary border-t-transparent rounded-full animate-spin" />
              </div>
            )}
            <img
              ref={imageRef}
              src={imageUrl}
              alt={title || '图像'}
              className={`max-w-none select-none ${imageLoaded ? 'loaded' : ''}`}
              style={{
                transform: `translate(${position.x}px, ${position.y}px) scale(${scale})`,
                transformOrigin: 'center center',
                transition: isDragging ? 'none' : 'transform 0.1s ease-out',
                cursor: scale > 1 ? (isDragging ? 'grabbing' : 'grab') : 'zoom-in',
                opacity: imageLoaded ? 1 : 0,
              }}
              loading="lazy"
              decoding="async"
              onLoad={() => setImageLoaded(true)}
              onError={(e) => {
                (e.target as HTMLImageElement).src = '/placeholder-image.png';
                setImageLoaded(true);
              }}
            />
          </div>

          {/* 元数据信息 */}
          {metadata && (
            <div className="absolute bottom-4 left-4 right-4 bg-white/90 p-4 rounded-lg max-h-[200px] overflow-y-auto">
              <div className="grid grid-cols-2 gap-2 text-sm">
                {Object.entries(metadata).map(([key, value]) => (
                  <div key={key} className="flex gap-2">
                    <span className="text-light-gray font-medium">{key}:</span>
                    <span className="text-ink">{String(value)}</span>
                  </div>
                ))}
              </div>
            </div>
          )}

          {/* 缩放提示 */}
          {scale > 1 && (
            <div className="absolute bottom-4 right-4 bg-black/70 text-white px-3 py-1 rounded-lg text-sm">
              {Math.round(scale * 100)}%
            </div>
          )}
        </div>
    </div>
  );
};

