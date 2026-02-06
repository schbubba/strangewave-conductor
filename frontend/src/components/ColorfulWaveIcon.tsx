import React from 'react';

const ColorfulWaveIcon: React.FC<{ className?: string }> = ({ className }) => (
  <svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 300 150" className={className}>
    <path d="M0 75 Q75 0, 150 75 T300 75" fill="none" stroke="currentColor" strokeWidth="15"/>
    <path d="M0 75 Q75 150, 150 75 T300 75" fill="none" stroke="currentColor" strokeWidth="15"/>
    <path d="M0 75 Q75 0, 150 75 T300 75" fill="none" stroke="currentColor" strokeWidth="10" transform="translate(0, 15)"/>
    <path d="M0 75 Q75 150, 150 75 T300 75" fill="none" stroke="currentColor" strokeWidth="10" transform="translate(0, -15)"/>
    <path d="M0 75 Q75 0, 150 75 T300 75" fill="none" stroke="currentColor" strokeWidth="5" transform="translate(0, 25)"/>
    <path d="M0 75 Q75 150, 150 75 T300 75" fill="none" stroke="currentColor" strokeWidth="5" transform="translate(0, -25)"/>
  </svg>
);

export default ColorfulWaveIcon;