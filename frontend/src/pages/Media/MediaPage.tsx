import React, { useEffect, useRef, useState } from 'react';
import { IonButton, IonIcon, IonContent, IonList, IonItem, IonLabel, IonImg, IonModal, useIonRouter, IonPage, IonCard, IonCardContent, IonText } from "@ionic/react";
import { folderOutline, chevronBackOutline, chevronForwardOutline } from "ionicons/icons";
import MediaServerHeader from '../../components/MediaServerHeader';
import ResumeVideoModal from '../../components/Modal/ResumeVideoModal';
import { MediaItem } from '../../types/MediaServer/MediaItem';
import { VideoPlayer } from '../../components/VideoPlayer';
import { useMediaServer } from '../../hooks/useMediaServer';

import './MediaPage.css';
import { useHistory, useParams } from 'react-router';
import { DirectoryInfo } from '../../types/MediaServer/DirectoryInfo';
import { useApi } from '../../hooks/useApi'

const desktopLayoutStyle = {
  display: 'flex',
  height: '100%',
  gap: '1rem',
  padding: '1rem'
};

const mediaListStyle = {
  flex: '0 0 400px',
  overflowY: 'auto' as const,
  transition: 'all 0.3s ease',
  maxHeight: 'calc(100vh - 56px)', // Subtract header height
  display: 'flex',
  flexDirection: 'column' as const
};

const mediaListCollapsedStyle = {
  flex: '0 0 0px',
  overflowY: 'auto' as const,
  overflow: 'hidden',
  transition: 'all 0.3s ease',
  maxHeight: 'calc(100vh - 56px)',
  display: 'flex',
  flexDirection: 'column' as const
};

const desktopPlayerStyle = {
  flex: '1',
  minWidth: 0
};

const collapseButtonStyle = {
  position: 'absolute' as const,
  left: '410px',
  top: '50%',
  transform: 'translateY(-50%)',
  zIndex: 1000,
  transition: 'left 0.3s ease'
};

const collapseButtonCollapsedStyle = {
  position: 'absolute' as const,
  left: '10px',
  top: '50%',
  transform: 'translateY(-50%)',
  zIndex: 1000,
  transition: 'left 0.3s ease'
};

const MediaPage: React.FC = () => {
  const [isListCollapsed, setIsListCollapsed] = useState(false);
  const initializedRef = useRef(false);
  const { deviceUUID, directoryId, itemId } = useParams<{ deviceUUID: string, directoryId: string, itemId?: string }>()


  const {
    currentDirectory,
    showVideo,
    showResumeModal,
    selectedIndex,
    videoPlayerRef,
    handleItemClick,
    handleBackClick,
    handleCloseClick,
    handleMetadataLoaded,
    handleVideoEnded,
    handleVideoClose,
    handleVideoTimeUpdate,
    handleVideoPlay,
    handleVideoPause,
    handleVolumeChange,
    handleRefresh,
    handleResume,
    setCurrentDirectory,
    browseDirectory,
    setShowResumeModal
  } = useMediaServer(directoryId)
const router = useHistory()
const { logDebug } = useApi()
  // Initialize directory

  const isDesktop = (): boolean => {
      const isMobile = /Android|webOS|iPhone|iPad|iPod|BlackBerry|IEMobile|Opera Mini/i.test(window.navigator.userAgent);
      return !isMobile 
  }

  const isSelected = (index: number) => {
    return selectedIndex !== -1 && selectedIndex === index 
  }

  const renderPortalPlayer = () => {
    if (!showVideo || isDesktop()) return null;

    return (
      <IonModal 
      isOpen={true} onDidDismiss={ () => handleVideoClose()}>
        {
          <VideoPlayer
            ref={videoPlayerRef}
            items={currentDirectory?.items}
            selectedIndex={selectedIndex}
            onClose={() => handleVideoClose()}
            onMetadataLoaded={(event) => handleMetadataLoaded(event)}
            onTimeUpdate={(event) => handleVideoTimeUpdate(event)}
            onPause={(event) => handleVideoPause(event)}
            onPlay={(event) => handleVideoPlay(event)}
            onEnded={(event) => handleVideoEnded(event)}
            onVolumeChange={(event) => handleVolumeChange(event)}
          />
        }
      </IonModal>
    )
  }  

  return (
    <IonPage>
      <MediaServerHeader
        showResume={true}
        onBack={() => { handleBackClick() }}
        onClose={() => { handleCloseClick() }}
        onRefresh={() => { handleRefresh() }}
        onResume={() => setShowResumeModal(true)}
        directory={currentDirectory}
        device={undefined}
        isLoading={false}
      />
<IonContent  scrollY={!isDesktop()}>
  <div style={isDesktop() ? desktopLayoutStyle : undefined}>
    {isDesktop() && (
      <IonButton
        fill="clear"
        style={isListCollapsed ? collapseButtonCollapsedStyle : collapseButtonStyle}
        onClick={() => setIsListCollapsed(!isListCollapsed)}
      >
        <IonIcon icon={isListCollapsed ? chevronForwardOutline : chevronBackOutline} />
      </IonButton>
    )}
    
    <div style={isDesktop() ? (isListCollapsed ? mediaListCollapsedStyle : mediaListStyle) : undefined}>
      <IonList className='ion-list'>
        {currentDirectory?.items?.map((item: MediaItem, index: number) => (
          <IonItem
            key={item.id}
            button
            detail={false}
            onClick={() => handleItemClick(index, item)}
            className={isSelected(index) ? 'item-selected' : undefined}
          >
            {item.isDirectory ? (
              <IonIcon
                className="thumbnail-img64"
                icon={folderOutline}
                slot="start"
                color="primary"
              />
            ) : (
              <IonImg
                className="thumbnail-img64"
                src={item.thumbnailUrl || '/assets/default-thumbnail.png'}
                slot="start"
              />
            )}
            <IonLabel>{item.title}</IonLabel>
          </IonItem>
        ))}
      </IonList>
    </div>

    {isDesktop() && selectedIndex !== -1 && (
      <div style={desktopPlayerStyle}>
        <VideoPlayer
            ref={videoPlayerRef}
            items={currentDirectory?.items}
            selectedIndex={selectedIndex}
            onClose={() => handleVideoClose()}
            onMetadataLoaded={(event) => handleMetadataLoaded(event)}
            onTimeUpdate={(event) => handleVideoTimeUpdate(event)}
            onPause={(event) => handleVideoPause(event)}
            onPlay={(event) => handleVideoPlay(event)}
            onEnded={(event) => handleVideoEnded(event)}
            onVolumeChange={(event) => handleVolumeChange(event)}
        />
      </div>
    )}
  </div>
</IonContent>
      <ResumeVideoModal
        isOpen={showResumeModal}
        deviceUID={deviceUUID}
        onClose={() => { setShowResumeModal(false) }}
        onItemClick={(videoTime) => handleResume(videoTime)}
      />
      {renderPortalPlayer()}
    </IonPage>
  );
};

export default MediaPage;