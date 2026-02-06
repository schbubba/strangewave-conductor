import React, { useState } from 'react';
import { IonContent, IonHeader, IonPage, IonTitle, IonToolbar, IonButton, IonList, IonItem, IonLabel, IonText, IonIcon } from "@ionic/react";

import unseSpeechToText from '../../hooks/useSpeechToText';
import { Browser } from "@capacitor/browser"

const TestPage: React.FC = () => {
    const [voiceText, setVoiceText] = useState<string>('');
    const url = "https://www.samsung.com/us/tvs/smart-tv/samsung-tv-apps/"

    const handle_click = async () => {
        Browser.open({ url: url })
    } 

    return (
        <IonPage>
            <IonHeader>
                <IonToolbar>
                    <IonTitle>Speach to Text Test</IonTitle>
                </IonToolbar>
            </IonHeader>
            <IonContent>
                <IonButton onClick={() => { handle_click() }}>Open URL</IonButton>
            </IonContent>
        </IonPage>
    );
}

export default TestPage;