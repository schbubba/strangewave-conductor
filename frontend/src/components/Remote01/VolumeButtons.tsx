import React from "react";
import { IonIcon } from "@ionic/react";
import { add, remove } from "ionicons/icons";
import './UpDown.css'
import FlatButton from "./base/FlatButton";
import { RemoteKeys } from "../../types/RemoteKeys";

interface VolumeButtonsProps {
    onClick: (key: RemoteKeys) => void;
}

const VolumeButtons: React.FC<VolumeButtonsProps> = ({ 
    onClick,
}) => {

    return (
        <div className="up-down-buttons-border-background">
            <div className="up-down-buttons">
                <FlatButton onClick={() => {onClick(RemoteKeys.volume_up)}}>
                    <IonIcon icon={add} />
                </FlatButton>
                <div>
                    VOL
                </div>
                <FlatButton onClick={() => {onClick(RemoteKeys.volume_down)}}>
                    <IonIcon icon={remove} />
                </FlatButton>
            </div>
        </div>
    );
};

export default VolumeButtons;