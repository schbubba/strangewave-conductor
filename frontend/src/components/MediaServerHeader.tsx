import { IonButton, IonButtons, IonHeader, IonIcon, IonTitle, IonToolbar } from "@ionic/react";
import { chevronBack, closeOutline, playCircleOutline, refreshOutline } from "ionicons/icons";
import ActivityIndicator from "./ActivityIndicator";
import { Device } from "../types/Device/DataModels";
import { DirectoryInfo } from "../types/MediaServer/DirectoryInfo";
import ColorfulEqualizerIcon from "./ColorfulEqualizerIcon";

interface MediaServerHeaderProps {
    onResume: () => void;
    onRefresh: () => void;
    onBack: () => void;
    onClose: () => void;
    directory: DirectoryInfo | undefined;
    device: Device | undefined;
    showResume: boolean;
    isLoading: boolean;
}

const MediaServerHeader: React.FC<MediaServerHeaderProps> = ({
    onResume,
    onRefresh,
    onBack,
    onClose,
    directory,
    device,
    showResume,
    isLoading
}) => {
    const getTitle = () => {
        if (directory && directory.name) {
            return directory.name;
        } else if (device && device.friendly_name) {
            return device.friendly_name;
        } else {
            return 'Media Player';
        }
    };

    return (
        <IonHeader>
        <IonToolbar>
        {directory?.id != "0" && (
          <IonButton onClick={onBack} fill="clear" className="back-button" slot='start'>
            <IonIcon icon={chevronBack} slot="start" color='primary'/>
            Back
          </IonButton>
        )}
          <IonTitle>{getTitle()}<ColorfulEqualizerIcon className="equalizer-icon" /></IonTitle>
          <IonButtons slot="end">
            <IonButton onClick={onRefresh}>
              <IonIcon icon={refreshOutline} />
            </IonButton>
            <IonButton onClick={onClose}>
              <IonIcon icon={closeOutline} />
            </IonButton>
          </IonButtons>
        </IonToolbar>
        <IonToolbar>
          <IonButtons slot="start">
            {showResume && (
              <IonButton onClick={onResume} fill="clear" className="resume-button">
                <IonIcon icon={playCircleOutline} slot="start" />
                Resume
              </IonButton>
            )}
          </IonButtons>
        </IonToolbar>
        <ActivityIndicator enabled={isLoading} />
      </IonHeader>
    );
}

export default MediaServerHeader;