import React, { forwardRef, ReactNode } from "react";
import './FlatButton.css'

interface FlatButtonProps {
    onClick?: () => void;
    onTouchStart?: () => void;
    onTouchEnd?: () => void;
    slot?: string;
    className?: string;
    children?: ReactNode;
}

const FlatButton = forwardRef<HTMLButtonElement, FlatButtonProps>(
    ({ 
        onClick, 
        onTouchStart,
        onTouchEnd,
        slot,
        className, children }, ref) => {
        return (
            <div className={className}>
                <button ref={ref} className="flat-button" onClick={onClick}
                onTouchStart={onTouchStart}
                onTouchEnd={onTouchEnd} slot={slot}>
                    {children}
                </button>
            </div>
        )
    }
);

export default FlatButton;