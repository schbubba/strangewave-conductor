import React, { useEffect, useRef, useState } from 'react';
import { IonContent, IonLabel, IonPage, IonPopover, IonSpinner, useIonRouter } from '@ionic/react';
import RemoteControl from '../../components/Remote01/RemoteControl';
import { RemoteKeys } from '../../types/RemoteKeys';
import { Key, VoiceCommand, VoiceCommands } from '../../domains/VoiceCommand/VoiceCommand';
import { VoiceControlState } from '../../components/Remote01/RemoteTop';
import VoiceCommandsModal from '../../components/Modal/VoiceCommandsModal';
import useSpeechToText from '../../hooks/useSpeechToText';

import './RemotePage.css';
import { useHaptic } from 'react-haptic';
import { Device } from '../../types/Device/DataModels';
import { useParams } from 'react-router';
import useSSE from '../../hooks/useSSE';
import { useAppState } from '../../hooks/useAppState';
import { useClient } from '../../domains/ClientContext';
import { useApi } from '../../hooks/useApi';

const RemotePage: React.FC = () => {

  const handleVoiceResponse = async (success: boolean) => {
    if(success) {
      await stopListening()
      setVoiceControlState(VoiceControlState.Default)
    }
  }

  const [showWaiting, setShowWaiting] = useState(false);
  const [recordedKeys, setRecordedKeys] = useState<Key[]>([]);
  const voiceControl = useSpeechToText(handleVoiceResponse); 
  const [voiceCommands, setVoiceCommands] = useState<VoiceCommands>(() => new VoiceCommands());
  const [recordingCommandName, setRecordingCommandName] = useState('');
  const timerRef = useRef<NodeJS.Timeout | null>(null);
  const [isRecording, setIsRecording] = useState(false);
  const [voiceControlState, setVoiceControlState] = useState<VoiceControlState>(VoiceControlState.Default);
  const [showVoiceCommands, setShowVoiceCommands] = useState(false);

  const router = useIonRouter();
  const { vibrate } = useHaptic({ hapticDuration: 100 });  
  const { deviceUUID } = useParams<{ deviceUUID: string, directoryId: string }>()
  
  const { clientId } = useClient()
  const { subscribe } = useSSE(clientId);
  const { sendKey } = useApi()
    const {
          appState,
          loading,
          error,
          updateDevice,
          removeDevice,
          updateVideoTime,
          removeVideoTime,
          setRemoteTabIndex
      } = useAppState();
      
  const setupModal = async () => {
    const loadSavedCommands = async () => {
      const loadedCommands = await VoiceCommands.loadCommands();
      setVoiceCommands(loadedCommands);
    };
    loadSavedCommands();
    setupVoiceControl();
    return () => {
        clearListeningTimer();
    };
  }

  useEffect(() => { 
    setupModal();
  }, []);

  const setupVoiceControl = async () => {
    voiceControl.on('results', (results) => {
        console.log(results)
        resetListeningTimer();
    });
  };

  const startListeningTimer = () => {
      clearListeningTimer();
      timerRef.current = setTimeout(() => {
          stopListening();
      }, 10000);
  };

  const clearListeningTimer = () => {
      if (timerRef.current) {
          clearTimeout(timerRef.current);
          timerRef.current = null;
      }
  };

  const resetListeningTimer = () => {
      if (voiceControlState === VoiceControlState.Listening) {
          startListeningTimer();
      }
  };

  const handleOnClose = () => {
    router.goBack();
  }

  const handleStartListening = async () => {
      setVoiceControlState(VoiceControlState.Listening);
      await voiceControl.startListening(deviceUUID);
      startListeningTimer();
  };

  const stopListening = async () => {
      setVoiceControlState(VoiceControlState.Default);
      let results = voiceControl.getResults();
      await voiceControl.stopListening();
      clearListeningTimer();

      await voiceControl.processVoiceCommandResults(results, voiceCommands, executeVoiceCommand);
  };

  const executeVoiceCommand = async (command: VoiceCommand) => {
      for (const key of command.keys) {
          // try {
          //     await handleRemoteClick(key.key);
          // } catch (error) {
          //     console.error(`Error sending command ${key.key}:`, error);
          // }
          // await new Promise(resolve => setTimeout(resolve, key.delay));
      }
  };

  const handleStartRecording = (commandName: string) => {
      setIsRecording(true);
      setRecordingCommandName(commandName);
      setRecordedKeys([]);
      setShowVoiceCommands(false);
  };

  const handleStopRecording = async () => {
      setIsRecording(false);
      if (recordingCommandName && recordedKeys.length > 0 && voiceCommands) {
          await voiceCommands.addCommand(recordingCommandName, recordingCommandName, recordedKeys);
          setVoiceCommands(new VoiceCommands(voiceCommands.getAllCommands()));
      }
      setRecordingCommandName('');
      setRecordedKeys([]);
  };

  const handleOnVoiceControl = async (state: VoiceControlState) => {
      if(state != undefined) {
          setVoiceControlState(state);
      }
      if(voiceControl.isCurrentlyListening()) {
          await stopListening();
      } else {
          await handleStartListening();
      }
  }

  const handleRemoteClick = async (key: RemoteKeys) => {
    if (isRecording) {
      setRecordedKeys(prevKeys => [...prevKeys, new Key(key as RemoteKeys, (key === RemoteKeys.home ? 500 : 100))]);
    }
    const device = appState?.selectedDevice
    const clientUUID = appState?.clientUUID
    await sendKey(deviceUUID, key)
    vibrate();
  };

  const handleRemoteTouchStart = async (key: RemoteKeys) => {
    // TODO: Implement touch start if needed
    vibrate()
  };

  const handleRemoteTouchEnd = async (key: RemoteKeys) => {
    // TODO: Implement touch end if needed
  };

  return (
    <IonPage>
      <IonContent fullscreen>
        <div className="remote-container">
          <RemoteControl 
            onClick={handleRemoteClick} 
            onTouchStart={handleRemoteTouchStart}
            onTouchEnd={handleRemoteTouchEnd}
            onOpenVoiceCommands={() => {setShowVoiceCommands(true)}}
            onStopRecording={handleStopRecording}
            onVoiceControlDown={handleOnVoiceControl}
            onVoiceControlUp={handleOnVoiceControl}
            voiceControlState={voiceControlState}
            isRecording={isRecording}
            onClose={() => { handleOnClose(); }}
             />
        </div>
        <IonPopover isOpen={showWaiting} className="waiting-popover">
          <div className="waiting-content">
            <IonSpinner name="crescent" />
            <IonLabel className="waiting-label">Waiting for TV authorization</IonLabel>
            <p className="waiting-message">Please confirm the connection on your TV screen.</p>
          </div>
        </IonPopover>
        {/* <IonPopover isOpen={showConnecting} className='waiting-popover'>
          <div className='waiting-connect'>
            <IonSpinner name='crescent' />
            <IonLabel className='waiting-label'>Waiting for connection</IonLabel>
          </div>
        </IonPopover> */}
        <VoiceCommandsModal
                isOpen={showVoiceCommands}
                onClose={() => setShowVoiceCommands(false)}
                voiceCommands={voiceCommands}
                onStartRecording={handleStartRecording}
            />
      </IonContent>
    </IonPage>
  );
};

export default RemotePage;