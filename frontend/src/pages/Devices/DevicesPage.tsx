import React, { useEffect, useState } from 'react';
import { IonList, IonItem, IonLabel, IonThumbnail, IonIcon, IonPage, IonContent, IonHeader, IonToolbar, IonSpinner, IonTitle, useIonRouter, useIonViewWillLeave } from '@ionic/react';
import { chevronForward } from 'ionicons/icons';
import ActivityIndicator from '../../components/ActivityIndicator';
import CustomIcon from '../../components/CustomIcon/CustomIcon';
import ColorfulEqualizerIcon from '../../components/ColorfulEqualizerIcon';
import { Device } from '../../types/Device/DataModels'
import './DevicesPage.css'
import { useAppState } from '../../hooks/useAppState';
import { useApi } from '../../hooks/useApi';

const DevicesPage: React.FC = () => {

  const [devices, setDevices] = useState<Device[]>([]);
  const router = useIonRouter();
  const { getDevices: getApiDevices } = useApi()
  const {
        updateDevice,
    } = useAppState();

  const startDiscovery = async () => {
    let intervalId: number;
    const intervalDuration = 20000;

    const getDevices = async () => {
      try {
        const response = await getApiDevices()
        if (response.ok) {
          const data = await response.json();
          const devices: Device[] = data.message;

          setDevices(devices);
        } else {
          console.error("Fetch failed:", response.status);
        }
      } catch (err) {
        console.error("Network error:", err);
      }
    };

    // run once immediately
    await getDevices();

    // poll every interval
    intervalId = window.setInterval(getDevices, intervalDuration);

    // If you want the ID later:
    // setDiscoveryInterval(intervalId);
  };


  useEffect(() => {
    const initDiscovery = async () => {
        await startDiscovery();
    };
    initDiscovery();
    return () => {
    };
  }, []);

  useIonViewWillLeave(() => {
  }, []);

  const handleDeviceSelect = async (device: Device) => {
      await updateDevice(device);
      router.push('/tabs/home');
  };



  return (
    <IonPage>
      <IonHeader>
        <IonToolbar>
          <IonTitle>Available Devices<ColorfulEqualizerIcon className="equalizer-icon" /></IonTitle>
        </IonToolbar>
        <ActivityIndicator />
      </IonHeader>
      <IonContent>
        {Object.keys(devices).length === 0 ? (
          <div className="ion-text-center ion-padding">
            <IonSpinner color='primary' />
            <p>Searching for devices...</p>
          </div>
        ) : (
          <IonList>
            {Object.values(devices).map((device: Device, index) => (
              <IonItem key={`${device.udn}-${index}`} onClick={() => handleDeviceSelect(device)}>
                <IonThumbnail slot="start" style={{ display: 'flex', justifyContent: 'center', alignItems: 'center' }}>
                  <CustomIcon name='device' color='primary' size={48} />
                </IonThumbnail>
                <IonLabel>
                  <h2>{device.friendly_name || 'Unknown Device'}</h2>
                  <p>{device.ip_address || 'Unknown IP'}</p>
                </IonLabel>
                <IonIcon icon={chevronForward} slot="end" />
              </IonItem>
            ))}
          </IonList>
        )}
      </IonContent>
    </IonPage>
  );
};

export default DevicesPage;