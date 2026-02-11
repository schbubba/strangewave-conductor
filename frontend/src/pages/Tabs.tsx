import React, { useCallback, useEffect } from 'react';
import { Redirect, Route } from 'react-router-dom';
import { IonIcon, IonLabel, IonRouterOutlet, IonTabBar, IonTabButton, IonTabs, useIonRouter } from '@ionic/react';
import { home, wifi, settings } from 'ionicons/icons';
import HomePage from './Home/HomePage';
import DevicesPage from './Devices/DevicesPage';
import SettingsPage from './Settings/SettingsPage';
import TestPage from './Test/TestPage';
import { useDarkMode } from '../hooks/useDarkMode';
import useSSE from '../hooks/useSSE';
import { useClient } from '../domains/ClientContext';

const Tabs: React.FC = () => {
  const isDarkMode = useDarkMode();
  const router = useIonRouter()
  const { clientId } = useClient()
  const { subscribe } = useSSE(clientId);

  const onMessage = useCallback((message: any) => {
    if (message.type === "intent") {
      handleAction(message.action, message)
    }
  }, []);

  const handleAction = (action: string, message: any) => {
      if (action === "resume") {
        handleResumeVideo(message)
      }
  }

  const handleResumeVideo = (message: any) => {
      const deviceUUID = message.data.deviceUUID
      const containerId = message.data.containerId
      const itemId = message.data.itemId
      router.push(`/Media/${deviceUUID}/${containerId}/${itemId}`, 'none')
  }

  useEffect(() => {
    if (!clientId) return;

    const unsubscribe = subscribe(onMessage, { actions: ['resume'] });
    
    return () => {
      if (unsubscribe) {
        unsubscribe();
      }
    };
  }, [clientId, subscribe, onMessage]);

  return (
    <IonTabs className={isDarkMode ? 'dark-theme' : 'light-theme'}>
      <IonRouterOutlet>
        <Redirect exact path="/" to="/tabs/home" />
        <Route path="/tabs/home" render={() => <HomePage />} exact={true} />
        <Route path="/tabs/devices" render={() => <DevicesPage />} exact={true} />
        <Route path="/tabs/settings" render={() => <SettingsPage />} exact={true} />
        <Route path="/tabs/test" render={() => <TestPage />} exact={true} />
      </IonRouterOutlet>
      
      <IonTabBar slot="bottom">
        <IonTabButton tab="home" href="/tabs/home">
          <IonIcon icon={home} color='primary' />
          <IonLabel color='primary'>Home</IonLabel>
        </IonTabButton>
        
        <IonTabButton tab="devices" href="/tabs/devices">
          <IonIcon icon={wifi} color='primary'/>
          <IonLabel color='primary'>Devices</IonLabel>
        </IonTabButton>
        
        <IonTabButton tab="settings" href="/tabs/settings">
          <IonIcon icon={settings} color='primary' />
          <IonLabel color='primary'>Settings</IonLabel>
        </IonTabButton>

        <IonTabButton tab="test" href="/tabs/test">
          <IonIcon icon={settings} color='warning' />
          <IonLabel color='warning'>Testing</IonLabel>
        </IonTabButton>
      </IonTabBar>
    </IonTabs>
  );
};

export default Tabs;