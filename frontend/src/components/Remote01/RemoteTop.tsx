import React, { useState, useEffect } from 'react';
import { IonIcon, IonLabel, useIonRouter } from "@ionic/react";
import { closeOutline, list, mic, power, search, settings, stop } from "ionicons/icons";
import RoundButton from './base/RoundButton';
import FlatButton from "./base/FlatButton";
import './RemoteTop.css';
import { RemoteKeys } from '../../types/RemoteKeys';
import TextButton from './base/TextButton';

export enum VoiceControlState {
  Default,
  Listening
}

interface RemoteTopProps {
    onClick: (key: RemoteKeys, state?: VoiceControlState) => void;
    onVoiceControlDown: (state: VoiceControlState) => void;
    onVoiceControlUp: (state: VoiceControlState)  => void;
    onStopRecording: () => void;
    onOpenVoiceCommands: () => void;
    onClose: () => void;
    className?: string;
    showSearchButton?: boolean;
    showRecording?: boolean;
    showVoiceControlButton?: boolean;
    showMoreButton?: boolean;
    voiceControlState?: VoiceControlState;
}

const RemoteTop: React.FC<RemoteTopProps> = ({
    onClick,
    onVoiceControlDown,
    onVoiceControlUp,
    onStopRecording,
    onOpenVoiceCommands,
    onClose,
    className,
    showSearchButton = true,
    showRecording = false,
    showVoiceControlButton = true,
    showMoreButton = true,
    voiceControlState = VoiceControlState.Default
}) => {
    const [longPressTimer, setLongPressTimer] = useState<NodeJS.Timeout | null>(null);
    const router = useIonRouter();

    const getVoiceControlButtonStyle = () => {
        switch (voiceControlState) {
            case VoiceControlState.Listening:
                return { color: '#FFC107' };
            default:
                return { color: '#007aff' }; // Default style
        }
    }

    const handleVoiceControlMouseDown = () => {
        const timer = setTimeout(() => {
            if (onVoiceControlDown) {
                onVoiceControlDown(VoiceControlState.Listening);
            }
        }, 3000);
        setLongPressTimer(timer);
    }

    const handleVoiceControlMouseUp = () => {
        if (longPressTimer) {
            clearTimeout(longPressTimer);
        }
        if (onVoiceControlUp) {
            onVoiceControlUp( 
                voiceControlState === VoiceControlState.Default ? 
                VoiceControlState.Listening : VoiceControlState.Default
            );
        }
    }

    const handleVoiceCommands = () => {
        onOpenVoiceCommands();
    }

    useEffect(() => {
        return () => {
            if (longPressTimer) {
                clearTimeout(longPressTimer);
            }
        };
    }, [longPressTimer]);

    return (
        <div className={className}>
            <div className="container-remote-top">
                <FlatButton className="button-power" onClick={() => onClick(RemoteKeys.power)}>
                    <IonIcon icon={power} />
                </FlatButton>
                {showSearchButton && (
                    <FlatButton className="button-search" onClick={() => onClick(RemoteKeys.Search)}>
                        <IonIcon icon={search} />
                    </FlatButton>
                )}
                <FlatButton className="button-close" onClick={onClose} slot='end'>
                    <IonIcon icon={closeOutline} />
                </FlatButton>
                {showMoreButton && (
                    <RoundButton className="button-more-button" onClick={() => onClick(RemoteKeys.More)}>
                        <IonIcon icon={settings} />
                        <IonLabel>123</IonLabel>
                        <div className="dots">
                            <span className="dot red"></span>
                            <span className="dot green"></span>
                            <span className="dot cyan"></span>
                            <span className="dot yellow"></span>
                        </div>
                    </RoundButton>
                )}
                {showRecording && (
                    <RoundButton className="button-record" onClick={onStopRecording}>
                        <IonIcon icon={stop} color="danger"/>
                    </RoundButton>
                )}
                {!showRecording && showVoiceControlButton && (
                    <RoundButton 
                        className="button-voice-control" 
                        onMouseDown={handleVoiceControlMouseDown}
                        onMouseUp={handleVoiceControlMouseUp}
                    >
                        <IonIcon icon={mic} style={getVoiceControlButtonStyle()}/>
                    </RoundButton>
                )}
                {!showRecording && showVoiceControlButton && (
                    <TextButton 
                        className="button-voice-commands" 
                        onClick={onOpenVoiceCommands}
                    >
                        Commands
                    </TextButton>
                )}
                
            </div>
        </div>
    );
};

export default RemoteTop;