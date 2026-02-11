import React, { useCallback, useEffect, useState } from 'react'
import { 
  IonButton, IonIcon, IonContent, IonList, IonItem, IonLabel, 
  IonImg, IonModal, IonPage 
} from "@ionic/react"
import { folderOutline, chevronBackOutline, chevronForwardOutline, closeOutline } from "ionicons/icons"
import MediaServerHeader from '../../components/MediaServerHeader'
import ResumeVideoModal from '../../components/Modal/ResumeVideoModal'
import { MediaItem } from '../../types/MediaServer/MediaItem'
import { MediaPlayer } from '../../components/MediaPlayer/MediaPlayer'
import { useMediaServer } from '../../hooks/useMediaServer'
import RoundProgress from '../../components/RoundProgress/RoundProgress'
import { useClient } from '../../domains/ClientContext'
import useSSE from '../../hooks/useSSE'
import { Actions } from '../../domains/sseService'
import { useParams } from 'react-router'
import './MediaPage.css'

const MediaPage: React.FC = () => {
  const { deviceUUID, directoryId } = useParams<{ deviceUUID: string, directoryId: string }>()
  const { clientId } = useClient()
  const { subscribe } = useSSE(clientId)
  
  const {
    currentDirectory,
    currentItem,
    selectedIndex,
    showPlayer,
    showProgress,
    showResumeModal,
    itemUUID,
    playerRef,
    setShowPlayer,
    setShowProgress,
    setShowResumeModal,
    handleItemClick,
    handleMetadataLoaded,
    handleEnded,
    handleTimeUpdate,
    handleClose,
    handleResume,
    handleDownloadComplete,
    handleRefresh,
    handleBack,
    handleCloseToHome
  } = useMediaServer(directoryId)

  const [percentage, setPercentage] = useState('100')
  const [isListCollapsed, setIsListCollapsed] = useState(false)

  // SSE handling for download progress
  const onSSEMessage = useCallback((message: any) => {
    if (message?.type !== 'intent') return

    if (message.action === 'download_progress') {
      const raw = Number(message.data.progress)
      if (!Number.isNaN(raw)) {
        const normalized = raw <= 1 ? Math.round(raw * 100) : Math.round(raw)
        setPercentage(normalized.toString())
      }
    }

    if (message.action === 'download_status') {
      const status = message.data.status
      if (status === 'downloading') {
        setShowProgress(true)
        setShowPlayer(false)
      }
      if (status === 'ready') {
        setShowProgress(false)
        if (playerRef.current) {
          const muted = playerRef.current.getMute()
          const paused = playerRef.current.getPaused()

          if (!muted) {
            playerRef.current.setMute(true)
          }

          setShowPlayer(true)

          playerRef.current.setMute(muted)

          if (paused) {
            playerRef.current.pause()
          }
        }
        setShowPlayer(true)
      }
    }

    if (message.action === 'download_complete') {
      // Reload the full file now that transcoding is complete
      handleDownloadComplete()
    }
  }, [setShowProgress, setShowPlayer, handleDownloadComplete])

  useEffect(() => {
    const unsubscribe = subscribe(onSSEMessage, { 
      actions: ['download_progress', 'download_status', 'download_complete'] 
    })
    return () => unsubscribe?.()
  }, [clientId, itemUUID, subscribe, onSSEMessage])

  const isDesktop = () => {
    return !/Android|webOS|iPhone|iPad|iPod|BlackBerry|IEMobile|Opera Mini/i.test(
      window.navigator.userAgent
    )
  }

  const renderProgressModal = () => (
    <IonModal isOpen={showProgress}>
      <div className="round-progress-container">
        <RoundProgress progressPercentage={percentage} label="Preparing Video" />
      </div>
    </IonModal>
  )

  const renderMobilePlayer = () => {
    if (!showPlayer || isDesktop() || !currentDirectory?.items || selectedIndex === -1) return null

    return (
      <IonModal isOpen={showPlayer} onDidDismiss={handleClose} className="mobile-player-modal">
        <div className="mobile-player-container">
          <IonButton 
            className="mobile-close-btn" 
            fill="clear" 
            onClick={handleClose}
          >
            <IonIcon icon={chevronBackOutline} />
            Close
          </IonButton>
          <MediaPlayer
            ref={playerRef}
            items={currentDirectory.items}
            selectedIndex={selectedIndex}
            autoPlay={true}
            onClose={handleClose}
            onMetadataLoaded={handleMetadataLoaded}
            onTimeUpdate={handleTimeUpdate}
            onEnded={handleEnded}
          />
        </div>
      </IonModal>
    )
  }

  const renderDesktopPlayer = () => {
    if (!isDesktop() || !currentDirectory?.items || selectedIndex === -1) return null

    if (showProgress) {
      return (
        <div className="desktop-player-container">
          <RoundProgress progressPercentage={percentage} label="Preparing Video" />
        </div>
      )
    }

    return (
      <div className="desktop-player-container">
        <MediaPlayer
          ref={playerRef}
          items={currentDirectory.items}
          selectedIndex={selectedIndex}
          autoPlay={true}
          onClose={handleClose}
          onMetadataLoaded={handleMetadataLoaded}
          onTimeUpdate={handleTimeUpdate}
          onEnded={handleEnded}
        />
      </div>
    )
  }

  return (
    <IonPage>
      <MediaServerHeader
        showResume={true}
        onBack={handleBack}
        onClose={handleCloseToHome}
        onRefresh={handleRefresh}
        onResume={() => setShowResumeModal(true)}
        directory={currentDirectory}
        device={undefined}
        isLoading={false}
      />

      <IonContent scrollY={!isDesktop()}>
        <div className={isDesktop() ? 'desktop-layout' : undefined}>
          {isDesktop() && (
            <IonButton
              fill="clear"
              className={isListCollapsed ? 'collapse-btn collapsed' : 'collapse-btn'}
              onClick={() => setIsListCollapsed(!isListCollapsed)}
            >
              <IonIcon icon={isListCollapsed ? chevronForwardOutline : chevronBackOutline} />
            </IonButton>
          )}

          <div className={isDesktop() ? (isListCollapsed ? 'media-list collapsed' : 'media-list') : undefined}>
            <IonList>
              {currentDirectory?.items?.map((item: MediaItem) => (
                <IonItem
                  key={item.id}
                  button
                  detail={false}
                  onClick={() => handleItemClick(item)}
                  className={currentItem?.id === item.id ? 'item-selected' : undefined}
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

          {renderDesktopPlayer()}
        </div>
      </IonContent>

      <ResumeVideoModal
        isOpen={showResumeModal}
        deviceUID={deviceUUID}
        onClose={() => setShowResumeModal(false)}
        onItemClick={handleResume}
      />
      
      {renderProgressModal()}
      {renderMobilePlayer()}
    </IonPage>
  )
}

export default MediaPage