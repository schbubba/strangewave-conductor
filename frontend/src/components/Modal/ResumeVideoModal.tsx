import React, { useEffect, useState, useRef } from "react"
import { IonButton, IonButtons, IonContent, IonHeader, IonIcon, IonImg, IonItem, IonItemOption, IonItemOptions, IonItemSliding, IonLabel, IonList, IonModal, IonTitle, IonToolbar, useIonViewWillEnter } from "@ionic/react"
import { closeOutline, playCircle } from "ionicons/icons"
import './ResumeVideoModal.css'
import { MediaItem } from "../../types/MediaServer/MediaItem"
import { useAppState } from "../../hooks/useAppState"
import { useParams } from "react-router"

interface ResumeVideoModalProps {
    onClose?: () => void;
    onItemClick?: (videoTime: MediaItem) => void;
    isOpen: boolean;
    deviceUID: string;
}

const ResumeVideoModal: React.FC<ResumeVideoModalProps> = ({ 
    onClose, 
    onItemClick, 
    isOpen, 
    deviceUID }) => {
    const [videoTimes, setVideoTimes] = useState<MediaItem[]>([])
    const slidingOptionsRef = useRef<(HTMLIonItemSlidingElement | null)[]>([]);
    const { appState, updateVideoTime } = useAppState()
    const { deviceUUID } = useParams<{ deviceUUID: string }>()

    useEffect(() => {
        const fetchAppState = async () => {
            setVideoTimes(appState?.videoTimes || []);
        };
        fetchAppState();
    }, [appState, deviceUID])

    const navigateToMediaServer = (videoTime: MediaItem) => {
        if(onItemClick && videoTime) {
            onItemClick(videoTime);
        }
    }

    const removeItem = async (index: number) => {
        const newTimes = videoTimes.filter((_, i) => i !== index);
        setVideoTimes(newTimes);
        await updateVideoTime(deviceUID, newTimes)
        try {
            // await AppStateService.setAppState({ ...currentState, videoTimes: newTimes });
        } catch (error) {
            console.error("Failed to update app state:", error);
        }

        // Close all open sliding options
        slidingOptionsRef.current.forEach((item) => {
            if (item) {
                item.close();
            }
        });
    }

    return (
        <IonModal isOpen={isOpen}>
            <IonHeader>
                <IonToolbar>
                    <IonTitle>Resume</IonTitle>
                    <IonButtons slot="end">
                        <IonButton onClick={onClose}>
                            <IonIcon icon={closeOutline} />
                        </IonButton>
                    </IonButtons>
                </IonToolbar>
            </IonHeader>
            <IonContent>
                <IonList>
                    {videoTimes.map((videoTime, index) => (
                        <IonItemSliding key={index} ref={el => { slidingOptionsRef.current[index] = el; }}>
                            <IonItem onClick={() => navigateToMediaServer(videoTime)}>
                                <IonImg className='thumbnail-img64' src={videoTime.thumbnailUrl} slot='start' />
                                <IonLabel>{videoTime.title}</IonLabel>
                                <IonIcon icon={playCircle} slot="end" />
                            </IonItem>
                            <IonItemOptions side="end">
                                <IonItemOption color="danger" onClick={() => removeItem(index)}>
                                    <IonLabel slot="end">Remove</IonLabel>
                                </IonItemOption>
                            </IonItemOptions>
                        </IonItemSliding>
                    ))}
                </IonList>
            </IonContent>
        </IonModal>
    )
}

export default ResumeVideoModal;