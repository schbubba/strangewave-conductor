import { IonContent } from "@ionic/react";
import RemoteTop, { VoiceControlState } from "./RemoteTop";
import RemoteMiddle from "./RemoteMiddle";
import RemoteBottom from "./RemoteBottom";
import { RemoteKeys } from '../../types/RemoteKeys';
import './RemoteControl.css';

interface RemoteControlProps {
    onClick: (key: RemoteKeys) => void;
    onTouchStart: (key: RemoteKeys) => void;
    onTouchEnd: (key: RemoteKeys) => void;
    onOpenVoiceCommands: () => void;
    onStopRecording: () => void;
    onClose: () => void;
    voiceControlState: VoiceControlState;
    isRecording: boolean;
    onVoiceControlDown: (state: VoiceControlState) => void;
    onVoiceControlUp: (state: VoiceControlState) => void;
}

export const RemoteControl: React.FC<RemoteControlProps> = ({
    onClick,
    onTouchStart,
    onTouchEnd,
    onOpenVoiceCommands,
    onStopRecording,
    onClose,
    voiceControlState,
    isRecording,
    onVoiceControlDown,
    onVoiceControlUp
}) => {

    return (
        <IonContent className="remote-control">
            <RemoteTop className="remote-section-top" 
                onClick={onClick}
                onClose={onClose}
                onStopRecording={onStopRecording}
                onOpenVoiceCommands={onOpenVoiceCommands}
                onVoiceControlDown={onVoiceControlDown}
                onVoiceControlUp={onVoiceControlUp}
                showSearchButton={false} 
                showRecording={isRecording}
                voiceControlState={voiceControlState} />
            <RemoteMiddle className="remote-section-middle" 
                onClick={onClick}
                onTouchStart={onTouchStart}
                onTouchEnd={onTouchEnd} />
            <RemoteBottom className="remote-section-bottom" 
                onClick={onClick} />
        </IonContent>
    );
};

export default RemoteControl;