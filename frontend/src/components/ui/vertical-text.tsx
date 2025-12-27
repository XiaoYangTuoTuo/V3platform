import React, { useState } from 'react';
import { RotateCcw, RotateCw } from 'lucide-react';
import { Button } from './button';

interface VerticalTextProps {
  children: React.ReactNode;
  className?: string;
  defaultVertical?: boolean;
}

export const VerticalText: React.FC<VerticalTextProps> = ({
  children,
  className = '',
  defaultVertical = false,
}) => {
  const [isVertical, setIsVertical] = useState(defaultVertical);

  return (
    <div className={`relative ${className}`}>
      <Button
        variant="ghost"
        size="sm"
        onClick={() => setIsVertical(!isVertical)}
        className="absolute top-2 right-2 z-10 bg-white/80 hover:bg-white shadow-sm"
        title={isVertical ? '切换为横排' : '切换为竖排'}
      >
        {isVertical ? (
          <RotateCcw className="w-4 h-4" />
        ) : (
          <RotateCw className="w-4 h-4" />
        )}
      </Button>
      <div
        className={`
          ${isVertical ? 'vertical-text-container' : ''}
          p-4 bg-white rounded-lg border border-gray-200
          transition-all duration-300
        `}
      >
        <div className={isVertical ? 'vertical-text font-serif-title' : 'font-sans-body'}>
          {children}
        </div>
      </div>
    </div>
  );
};


