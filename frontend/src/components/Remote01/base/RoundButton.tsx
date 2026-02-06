import React, { CSSProperties, ReactNode } from "react";
import './RoundButton.css'

interface RoundButtonProps {
    children?: ReactNode;
    className?: string;
    onClick?: () => void;
    onMouseDown?: () => void;
    onMouseUp?: () => void;
    onTouchStart?: () => void;
    onTouchEnd?: () => void;
}

const RoundButton: React.FC<RoundButtonProps> = ({ 
    children, 
    className, 
    onClick,
    onMouseDown,
    onMouseUp,
    onTouchStart,
    onTouchEnd 
}) => {
    return (
        <div className={`round-button-border ${className || ''}`}>
            <button 
            className="round-button" 
            onClick={onClick} 
            onMouseDown={onMouseDown} 
            onMouseUp={onMouseUp}
            onTouchStart={onTouchStart}
            onTouchEnd={onTouchEnd}>
                {children}
            </button>
        </div>
    );
};

export default RoundButton;