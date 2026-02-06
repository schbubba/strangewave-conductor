import React, { useActionState, useCallback, useEffect, useState } from 'react';
import { Swiper, SwiperSlide } from 'swiper/react';
import { Swiper as SwiperType } from 'swiper';
import 'swiper/css';
import '@ionic/react/css/ionic-swiper.css';
import VolumeChannelButtons from './VolumeChannelButtons';
import './RemoteBottom.css'
import NumericKeypad from './NumericKeypad';
import ColorButtons from './ColorButtons';
import { useIonViewWillEnter } from '@ionic/react';
import { RemoteKeys } from '../../types/RemoteKeys';
import { Application } from '../../types/Device/DataModels';
import { useChunkArray } from '../../hooks/useChunkArray';
import { useAppState } from '../../hooks/useAppState';
import { useApi } from '../../hooks/useApi';
import { useParams } from 'react-router';


interface RemoteBottomProps {
    onClick: (key: RemoteKeys) => void;
    className?: string;
}

const RemoteBottom: React.FC<RemoteBottomProps> = ({
    onClick,
    className
}) => {
  const [swiper, setSwiper] = useState<SwiperType>();
  const [activeIndex, setActiveIndex] = useState(0);
  const [initialSlide, setInitialSlide] = useState(0);
  const [applicationGroups, setApplicationGroups] = useState<Application[][]>([])
  const {appState, setRemoteTabIndex} = useAppState()
  const {launchApp} = useApi()
  const { deviceUUID } = useParams<{ deviceUUID: string }>();

  const fetchAppState = useCallback(async () => {

    setActiveIndex(appState?.remoteTabIndex || 0);
    setInitialSlide(appState?.remoteTabIndex || 0);

    if (swiper && swiper.activeIndex !== appState?.remoteTabIndex || 0) {
      swiper.slideTo(appState?.remoteTabIndex || 0);
    }

    if (appState) {
      const device = appState.devices.find(d => d.uuid === deviceUUID);
      if (device) {
        const applications = device.applications ?? [];
        setApplicationGroups(useChunkArray(applications, 5));
      }
    }
  }, [appState, deviceUUID, swiper]);

  useEffect(() => {
    fetchAppState();
  }, [appState, fetchAppState]);

  useIonViewWillEnter(() => {
    fetchAppState();
  }, [fetchAppState]);

  useEffect(() => {
    if (swiper && swiper.activeIndex !== activeIndex) {
      swiper.slideTo(activeIndex);
    }
  }, [activeIndex, swiper, applicationGroups]);

  const handleSlideChange = async (swiper: SwiperType) => {
    setActiveIndex(swiper.activeIndex);
    await setRemoteTabIndex(swiper.activeIndex)
  };

  const handleAppClick = async (app_id: string) => {
    await launchApp(deviceUUID, app_id)
  }

  return (
    <div className={className}>
        <div className="container-remote-bottom" style={containerStyle}>
            <Swiper
                onSwiper={setSwiper}
                onSlideChange={handleSlideChange}
                initialSlide={initialSlide}
                speed={400}
                style={{ height: '100%' }}
            >
                <SwiperSlide>
                  <div style={slideStyle}>
                    <ColorButtons onClick={onClick}/>
                  </div>
                </SwiperSlide>
                <SwiperSlide>
                  <div style={slideStyle}>
                    <NumericKeypad onClick={onClick}/>
                  </div>
                </SwiperSlide>
                <SwiperSlide>
                  <div style={slideStyle}>
                    <VolumeChannelButtons
                      onClick={onClick} />
                  </div>
                </SwiperSlide>
                {applicationGroups?.map((group, groupIndex) => (
                  <SwiperSlide>
                    <div>
                      {group.map((application, appIndex) => (
                        <img className='app-icon'
                          key={application.id}
                          src={application.icon_url}
                          onClick={() => handleAppClick(application.id)}
                          alt={application.name}
                        />
                      ))}
                    </div>
                  </SwiperSlide>
                ))}
            </Swiper>
            <div style={paginationStyle}>
              {Array.from({ length: applicationGroups.length + 3 }).map((_, index) => (
                <span
                  key={index}
                  style={{
                    ...dotStyle,
                    backgroundColor: index === activeIndex ? "#fff" : "#666",
                  }}
                  onClick={() => swiper?.slideTo(index)}
                />
              ))}
            </div>
        </div>
    </div>
  );
};

const containerStyle: React.CSSProperties = {
    height: '150px',
    width: '100%',
    position: 'relative',
};  

const slideStyle: React.CSSProperties = {
  display: 'flex',
  justifyContent: 'center',
  alignItems: 'center',
  height: '100%',
  width: '100%'
};

const paginationStyle: React.CSSProperties = {
  position: 'absolute',
  bottom: '-20px',
  left: '0',
  right: '0',
  display: 'flex',
  justifyContent: 'center',
  alignItems: 'center',
  zIndex: 10,
};

const dotStyle: React.CSSProperties = {
  width: '8px',
  height: '8px',
  borderRadius: '50%',
  margin: '0 4px',
  cursor: 'pointer',
};

export default RemoteBottom;