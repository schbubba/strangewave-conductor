import React, { useState, useEffect, useRef } from 'react';
import { IonContent, IonHeader, IonPage, IonTitle, IonToolbar, IonCard, IonCardContent, IonLabel, IonIcon, IonActionSheet, createGesture, Gesture, GestureConfig, IonModal, IonButton, IonInput, IonButtons, useIonRouter } from '@ionic/react';
import { useIonViewWillEnter } from '@ionic/react';
import { getAppStateService } from '../../domains/ServiceFactory';
import AppState from '../../types/AppState';
import { tv, albums, helpCircle, close, cloud, closeOutline } from 'ionicons/icons';
import { DeviceType } from '../../types/Device/DeviceType';
import ColorfulEqualizerIcon from '../../components/ColorfulEqualizerIcon';
import { useDarkMode } from '../../hooks/useDarkMode';
import { Device } from '../../types/Device/DataModels';

import './HomePage.css'
import useSSE from '../../hooks/useSSE';
import { useAppState } from '../../hooks/useAppState';
import { useClient } from '../../domains/ClientContext';

const HomePage: React.FC = () => {
  const [showActionSheet, setShowActionSheet] = useState(false);
  const [actionSheetDevice, setActionSheetDevice] = useState<Device | null>(null);
  const [isEditModalOpen, setIsEditModalOpen] = useState(false);
  const [editingDevice, setEditingDevice] = useState<Device | null>(null);
  const newDeviceNameRef = useRef<HTMLIonInputElement>(null);
  const isDarkMode = useDarkMode();
  const router = useIonRouter();
  const { clientId } = useClient()
  const { subscribe } = useSSE(clientId);
  const {
        appState,
        getAppState,
        updateDevice,
        removeDevice,
    } = useAppState();


  useEffect(() => {
    updateDevices()
  }, [appState]) 

  useIonViewWillEnter(() => {
    if (clientId) {
      getAppState(clientId)
    }
  }, [appState?.devices])

  const updateDevices = async () => {
    if (appState && appState.devices) {
      appState.devices.forEach(device => {
        longPressGesture(device)
      })
    }
  }

  const handleGoToDevice = async (device: Device) => {
    switch(device.type) {
      case DeviceType.remote:
        router.push(`/Remote/${device.uuid}`);
        break;
      case DeviceType.renderer:
      // case DeviceType.Cloud:
         router.push(`/Media/${device.uuid}/0`);
         break;
    }
  };

  const handleRemoveDevice = async (device: Device) => {
    await removeDevice(device.uuid);
  };

  const handleEditDevice = (device: Device) => {
    setEditingDevice(device);
    setIsEditModalOpen(true);
    setShowActionSheet(false);
    setTimeout(() => {
      if (newDeviceNameRef.current) {
        newDeviceNameRef.current.value = device.friendly_name || '';
      }
    }, 100);
  };

  const handleSaveDeviceName = async () => {
    const newDeviceName = newDeviceNameRef.current?.value || '';
    if (editingDevice && newDeviceName.toString().trim()) {
      const updatedDevice = { ...editingDevice, friendlyName: newDeviceName.toString().trim() };
      await updateDevice(updatedDevice);
      setIsEditModalOpen(false);
    }
  };

  const getDeviceIcon = (deviceType?: DeviceType) => {
    switch(deviceType) {
      case DeviceType.remote:
        return tv;
      case DeviceType.renderer:
         return albums;
      // case DeviceType.Cloud:
      //   return cloud;
      default:
        return helpCircle;
    }
  };

  const longPressGesture = (device: Device) => {
    let longPressTimeout: NodeJS.Timeout;

    const gesture: Gesture = createGesture({
      el: document.getElementById(`device-card-${device.uuid}`) as HTMLElement,
      gestureName: 'long-press',
      threshold: 0,
      onStart: () => {
        longPressTimeout = setTimeout(() => {
          setActionSheetDevice(device);
          setShowActionSheet(true);
        }, 500); // 500ms for long press
      },
      onEnd: () => {
        clearTimeout(longPressTimeout);
      },
    } as GestureConfig);
    gesture.enable();
  };

  return (
    <IonPage className={isDarkMode ? 'dark-theme' : 'light-theme'}>
      <IonHeader>
        <IonToolbar>
          <IonTitle>StrangeWave
          <ColorfulEqualizerIcon className="equalizer-icon" />
          </IonTitle>
        </IonToolbar>
      </IonHeader>
      <IonContent>
        <div className="card-container">
          {appState?.devices && appState.devices.map((device, index) => (
            <IonCard 
              key={index} 
              id={`device-card-${device.uuid}`} 
              className='device-card' 
            >
              <IonCardContent onClick={() => handleGoToDevice(device)}>
                <div className="device-content">
                  <IonIcon 
                    icon={getDeviceIcon(device.type)} 
                    color={device.type === DeviceType.Unknown ? 'medium' : 'primary'}
                    className="device-icon"
                  />
                  <IonLabel>{device.friendly_name || 'Unknown Device'}</IonLabel>
                </div>
              </IonCardContent>
            </IonCard>
          ))}
        </div>
      </IonContent>
      <IonActionSheet
        isOpen={showActionSheet}
        onDidDismiss={() => {
          setShowActionSheet(false);
        }}
        buttons={[
          {
            text: 'Edit',
            handler: () => {
              if (actionSheetDevice) {
                handleEditDevice(actionSheetDevice);
              }
            },
          },
          {
            text: 'Remove',
            role: 'destructive',
            handler: () => {
              if (actionSheetDevice) {
                handleRemoveDevice(actionSheetDevice);
              }
            },
          },
          {
            text: 'Cancel',
            role: 'cancel',
          },
        ]}
      />
      <IonModal isOpen={isEditModalOpen} onDidDismiss={() => setIsEditModalOpen(false)}>
        <IonHeader>
          <IonToolbar>
            <IonTitle>Edit Device Name</IonTitle>
            <IonButtons slot="end">
              <IonButton onClick={() => setIsEditModalOpen(false)}>
                <IonIcon icon={close} />
              </IonButton>
            </IonButtons>
          </IonToolbar>
        </IonHeader>
        <IonContent className="ion-padding">
        <IonInput
            ref={newDeviceNameRef}
            placeholder="Enter new device name"
          />
          <IonButton expand="block" onClick={handleSaveDeviceName}>
            Save
          </IonButton>
        </IonContent>
      </IonModal>
    </IonPage>
  );
};

export default HomePage;