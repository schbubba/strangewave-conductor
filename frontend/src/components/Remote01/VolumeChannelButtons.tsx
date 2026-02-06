import React from "react";
import { IonIcon } from "@ionic/react";
import { volumeMute, list } from "ionicons/icons";
import VolumeButtons from "./VolumeButtons";
import ChannelButtons from "./ChannelButtons";
import RoundButton from "./base/RoundButton";
import './VolumeChannelButtons.css';
import { RemoteKeys } from "../../types/RemoteKeys";

export interface VolumeChannelProps {
    onClick: (key: RemoteKeys) => void;
}

const VolumeChannelButtons: React.FC<VolumeChannelProps> = ({
    onClick,
}) => {
    
    return(
        <div className="volume-controls-container">
            <VolumeButtons onClick={onClick}/>
            <RoundButton onClick={() => {onClick(RemoteKeys.mute)}}>
                <IonIcon icon={volumeMute} />
            </RoundButton>            
            <RoundButton onClick={() => {onClick(RemoteKeys.guide)}}>
                <IonIcon icon={list} />
            </RoundButton>
            <ChannelButtons onClick={onClick}/>
        </div>
    );
};

export default VolumeChannelButtons;