import React, { useEffect, useState, useRef } from 'react';

interface ActivityIndicatorProps {
  enabled?: boolean;
  color?: string;
  height?: number | string;
  speed?: number;
  glowWidth?: number;
}


interface ActivityIndicatorProps {
  enabled?: boolean;
  paused?: boolean;
  color?: string;
  height?: number | string;
  speed?: number;
  glowWidth?: number;
}

const ActivityIndicator: React.FC<ActivityIndicatorProps> = ({ 
  enabled = true, 
  paused = false,
  color = 'var(--ion-color-primary)',
  height = '1px',
  speed = 2,
  glowWidth = 20
}) => {
  const getRgba = (color: string, alpha: number): string => {
    if (color.startsWith('var(')) {
      return `rgba(var(${color.slice(4, -1)}-rgb), ${alpha})`;
    }
    return color.startsWith('#') 
      ? `${color}${Math.round(alpha * 255).toString(16).padStart(2, '0')}`
      : `${color.slice(0, -1)}, ${alpha})`;
  };

  return (
    <div
      style={{
        width: '100%',
        height: typeof height === 'number' ? `${height}px` : height,
        background: 'black',
        position: 'relative',
        overflow: 'hidden',
      }}
    >
      <div
        style={{
          position: 'absolute',
          width: `${glowWidth}%`,
          height: '100%',
          background: `linear-gradient(to right, 
            ${getRgba(color, 0)}, 
            ${getRgba(color, 1)} 50%, 
            ${getRgba(color, 0)})`,
          left: enabled ? undefined : `${50 - glowWidth / 2}%`,
          animation: enabled ? `slide ${speed}s linear infinite` : 'none',
          animationPlayState: paused ? 'paused' : 'running',
        }}
      />
      <style>{`
        @keyframes slide {
          from { transform: translateX(-100%); }
          to { transform: translateX(${100 / (glowWidth / 100)}%); }
        }
      `}</style>
    </div>
  );
};

export default ActivityIndicator;

