import React, { useEffect, useRef, useState } from 'react';
import { Color } from '@ionic/core';
import keyboardIcon from './icons/keyboard.svg';
import equalizerIcon from './icons/equalizer.svg';
import deviceIcon from './icons/device.svg';

type IconName = 'keyboard' | 'equalizer' | 'device';

interface IconMap {
  [key: string]: string;
}

const iconMap: IconMap = {
  keyboard: keyboardIcon,
  equalizer: equalizerIcon,
  device: deviceIcon,
};

interface CustomIconProps {
  name: IconName;
  size?: number;
  color?: Color;
  className?: string;
}

const CustomIcon: React.FC<CustomIconProps> = ({ 
  name, 
  size = 24, 
  color = 'primary',
  className = ''
}) => {
  const iconSrc = iconMap[name];
  const [svgContent, setSvgContent] = useState<string | null>(null);
  const containerRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    if (iconSrc) {
      fetch(iconSrc)
        .then(response => response.text())
        .then(svgText => {
          setSvgContent(svgText);
        })
        .catch(error => console.error('Error loading SVG:', error));
    }
  }, [iconSrc]);

  useEffect(() => {
    if (svgContent && containerRef.current) {
      containerRef.current.innerHTML = svgContent;
      const svgElement = containerRef.current.querySelector('svg');
      if (svgElement) {
        svgElement.setAttribute('width', `${size}px`);
        svgElement.setAttribute('height', `${size}px`);
        svgElement.setAttribute('class', `ion-color-${color}`);
      }
    }
  }, [svgContent, size, color]);

  if (!iconSrc) {
    console.warn(`Icon "${name}" not found`);
    return null;
  }

  return (
    <div 
      ref={containerRef}
      className={`${className} ion-color-${color}`}
      style={{ 
        width: `${size}px`, 
        height: `${size}px`,
        display: 'inline-block'
      }}
    />
  );
};

export default CustomIcon;