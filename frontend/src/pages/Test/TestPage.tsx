import React, { useCallback, useEffect, useState } from 'react';
import {
  IonContent,
  IonHeader,
  IonModal,
  IonPage,
  IonTitle,
  IonToolbar
} from '@ionic/react';

import { useClient } from '../../domains/ClientContext';
import useSSE from '../../hooks/useSSE';
import RoundProgress from '../../components/RoundProgress/RoundProgress';

const TestPage: React.FC = () => {
    const [percentage, setPercentage] = useState('0');
    const [label] = useState('Preparing video');
    const { clientId } = useClient()
    const { subscribe } = useSSE(clientId)

    const onMessage = useCallback((message: any) => {
    if (
        message?.type === 'intent' &&
        message?.action === 'download_progress' &&
        message?.data?.itemId === 'test'
    ) {
        const raw = Number(message.data.progress);

        if (!Number.isNaN(raw)) {
        const normalized =
            raw <= 1 ? Math.round(raw * 100) : Math.round(raw);

        setPercentage(normalized.toString());
        }
    }
    }, []);

    useEffect(() => {
        const unsubscribe = subscribe(onMessage, { actions: ['download_progress'] });
        return () => {
        if (unsubscribe) {
            unsubscribe();
        }
        };
    }, [clientId]);

  return (
    <IonPage>
      <IonHeader>
        <IonToolbar>
          <IonTitle>Test Progress</IonTitle>
        </IonToolbar>
      </IonHeader>

      <IonContent className="ion-padding">
        <div className="round-progress-container">
          <RoundProgress
            progressPercentage={percentage}
            label={label}
          />
        </div>
      </IonContent>
    </IonPage>
  );
};

export default TestPage;
