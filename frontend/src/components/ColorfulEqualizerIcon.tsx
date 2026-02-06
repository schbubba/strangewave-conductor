import React from 'react';

const ColorfulEqualizerIcon: React.FC<{ className?: string }> = ({ className }) => (
  <svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 200 100" className={className}>
    <rect x="0" y="0" width="200" height="100" fill="none" />
    
    <rect x="10" y="70" width="20" height="30" rx="10" fill="#4169E1" />
    <rect x="40" y="30" width="20" height="70" rx="10" fill="#32CD32" />
    <rect x="70" y="10" width="20" height="90" rx="10" fill="#FFD700" />
    <rect x="100" y="50" width="20" height="50" rx="10" fill="#FFA500" />
    <rect x="130" y="20" width="20" height="80" rx="10" fill="#FF4500" />
    <rect x="160" y="40" width="20" height="60" rx="10" fill="#FF1493" />
  </svg>
);

export default ColorfulEqualizerIcon;