import React from 'react';
import { IonRippleEffect } from '@ionic/react';

interface TextButtonProps {
    onClick: () => void;
    className?: string;
    children: React.ReactNode;
}

const TextButton: React.FC<TextButtonProps> = ({ onClick, className = '', children }) => {
    return (
        <button 
            className={`ion-activatable ripple-parent ${className}`} 
            onClick={onClick}
        >
            {children}
            <IonRippleEffect />
        </button>
    );
};

export default TextButton;