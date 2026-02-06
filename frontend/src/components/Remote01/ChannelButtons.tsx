import React from "react";
import { IonIcon } from "@ionic/react";
import { chevronDown, chevronUp } from "ionicons/icons";
import './UpDown.css'
import FlatButton from "./base/FlatButton";
import { RemoteKeys } from "../../types/RemoteKeys";

interface ChannelButtonsProps {
    onClick: (key: RemoteKeys) => void;
}

const ChannelButtons: React.FC<ChannelButtonsProps> = ({
    onClick
}) => {
    
    return (
        <div className="up-down-buttons-border-background">
        <div className="up-down-buttons">
            <FlatButton onClick={() => {onClick(RemoteKeys.channel_up)}}>
                <IonIcon icon={chevronUp} />
            </FlatButton>
            <div>
                CH
            </div>
            <FlatButton onClick={() => {onClick(RemoteKeys.channel_down)}}>
                <IonIcon icon={chevronDown} />
            </FlatButton>
        </div>
        </div>
    );
};

export default ChannelButtons;