import React, { useEffect, useState } from 'react';
import { Redirect, Route } from 'react-router-dom';
import {
  IonApp,
  IonRouterOutlet,
  setupIonicReact
} from '@ionic/react';
import { IonReactRouter } from '@ionic/react-router';
import Tabs from './pages/Tabs';
import { useDarkMode } from './hooks/useDarkMode';

/* Core CSS required for Ionic components to work properly */
import '@ionic/react/css/core.css';

/* Basic CSS for apps built with Ionic */
import '@ionic/react/css/normalize.css';
import '@ionic/react/css/structure.css';
import '@ionic/react/css/typography.css';

/* Optional CSS utils that can be commented out */
import '@ionic/react/css/padding.css';
import '@ionic/react/css/float-elements.css';
import '@ionic/react/css/text-alignment.css';
import '@ionic/react/css/text-transformation.css';
import '@ionic/react/css/flex-utils.css';
import '@ionic/react/css/display.css';

/* Theme variables */
import './theme/variables.css';
import './App.css';
import RemotePage from './pages/Remote/RemotePage';
import MediaPage from './pages/Media/MediaPage';
import GoogleAuthPage from './pages/GoogleAuthPage';
import { ClientContext } from './domains/ClientContext';
import { useApi } from './hooks/useApi';

setupIonicReact();

const App: React.FC = () => {
  const isDarkMode = useDarkMode();
  const [clientId, setClientId] = useState<string | null>(null);
  const { handshake, logError } = useApi()

  useEffect(() => {
    const init = async () => {
      let client_id = await handshake()
      setClientId(client_id)
      console.log(`Handshake: ${client_id}`)
    };
    
    init();
  }, [clientId]);

  // window.onerror = function(message, source, lineno, colno, error) {
  //   logError(message, source, lineno, colno, error)
  // };

  // window.addEventListener('unhandledrejection', (event) => {
  //   logError(undefined, undefined, undefined, undefined, event)
  // })

  return (
    <ClientContext.Provider value={{ clientId, setClientId }}>
      <IonApp className={isDarkMode ? 'dark-theme' : 'light-theme'}>
        <IonReactRouter>
          <IonRouterOutlet>
            <Route path="/tabs" component={Tabs} />
            <Redirect exact from="/" to="/tabs/home" />
            <Route path="/Media/:deviceUUID/:directoryId/:itemId?" component={MediaPage} />
            <Route path="/Remote/:deviceUUID" component={RemotePage} />
            <Route path="/GoogleAuthPage" component={GoogleAuthPage} />
          </IonRouterOutlet>
        </IonReactRouter>
      </IonApp> 
    </ClientContext.Provider>
  );
};

export default App;