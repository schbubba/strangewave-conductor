import React from 'react';
import { IonContent, IonHeader, IonPage, IonTitle, IonToolbar } from '@ionic/react';
import ColorfulEqualizerIcon from '../../components/ColorfulEqualizerIcon';

import './SettingsPage.css'

const SettingsPage: React.FC = () => {
  return (
    <IonPage>
      <IonHeader>
        <IonToolbar>
          <IonTitle>Settings<ColorfulEqualizerIcon className="equalizer-icon" /></IonTitle>
        </IonToolbar>
      </IonHeader>
      <IonContent className="ion-padding">
        <h2>Settings</h2>
        <p>Settings options will be added here.</p>
      </IonContent>
    </IonPage>
  );
};

export default SettingsPage;