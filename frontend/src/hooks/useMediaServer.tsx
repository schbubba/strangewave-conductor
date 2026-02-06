// hooks/useMediaServer.ts
import { useState, useEffect, useCallback, useRef } from 'react'
import { useHistory, useParams } from 'react-router-dom'
import AppState from '../types/AppState'
import { DirectoryInfo } from '../types/MediaServer/DirectoryInfo'
import { MediaItem } from '../types/MediaServer/MediaItem'
import { VideoPlayerEvent, VideoPlayerMethods } from '../components/VideoPlayer'
import { useAppState } from './useAppState'
import { useApi } from './useApi'


export const useMediaServer = (directoryId: string) => {
  const router = useHistory()
  const [currentDirectory, setCurrentDirectory] = useState<DirectoryInfo | undefined>()
  const [showVideo, setShowVideo] = useState(false)
  const [selectedIndex, setSelectedIndex] = useState(-1)
  const [showResumeModal, setShowResumeModal] = useState(false)
  const videoPlayerRef = useRef<VideoPlayerMethods>(null)
  const lastSavedSecondRef = useRef<number | null>(null)
  const { appState } = useAppState()
  const { deviceUUID, itemId } = useParams<{ deviceUUID: string, itemId?: string }>()
  const { browseDirectory } = useApi()

  const {
    updateVideoTime,
    removeVideoTime,
  } = useAppState();

  useEffect(() => {
    // if (initializedRef.current) return;
    // initializedRef.current = true;
    const initializePage = async () => {
      if (deviceUUID) {
        try {
          const response = await browseDirectory(deviceUUID, directoryId)
          const json = await response.json()
          console.log(json.data)
          const container: DirectoryInfo = json.data

          if (appState && container) {
            handleTimeMap(appState, container)
          }

          if (itemId && container.items) {
            const item = container.items.find(i => i.id.toString() === itemId)
            const index = container.items.findIndex(i => i.id.toString() === itemId) || -1
            if (item && index !== -1) {
              handleItemClick(index, item)
            }
          }

        } catch (error) {
          console.error('Failed to load directory:', error)
        }
      }
    }

    initializePage()
  }, [appState])


  const handleTimeMap = (appState: AppState, container: DirectoryInfo) => {
      if (appState && container && container.items) {
        const videoTimeMap = new Map<string, number>()

        for (const item of appState.videoTimes) {
          if (item.id && item.deviceUUID && item.currentTime != null) {
            videoTimeMap.set(`${item.id}`, item.currentTime)
          }
        }

        container.items = container.items.map(item => {
          const currentTime = videoTimeMap.get(`${item.id}`)
          return currentTime != null ? { ...item, currentTime } : item
        })
      }
      setCurrentDirectory(container)
  }

  const handleRefresh = useCallback(() => {
    if (currentDirectory) {
      window.location.reload()
    }
  }, [currentDirectory])

  const handleResume = useCallback(async (videoTime: MediaItem) => {
    setShowResumeModal(false)

    // allow the modal to actually close visually
    await Promise.resolve()
    
    if (itemId === videoTime.id.toString()) {
      const index =
        currentDirectory?.items?.findIndex(i => i.id.toString() === itemId) ?? -1

      if (index !== -1) {
        handleItemClick(index, videoTime)
      }
    } else {
      router.push(
        `/Media/${videoTime.deviceUUID}/${videoTime.parentId}/${videoTime.id}`,
        'forward'
      )
    }
  }, [itemId, currentDirectory, setShowResumeModal, showResumeModal])


  const handleItemClick = useCallback((index: number, item: MediaItem) => {
    if (item.isDirectory) {
      router.push(`/Media/${deviceUUID}/${item.id}`, 'forward')
    } else {
      item.deviceUUID = deviceUUID
      item.resumed = false
      setSelectedIndex(index)
      setShowVideo(true)
    }
  }, [currentDirectory, deviceUUID])

  const handleBackClick = useCallback(() => {
    router.goBack()
  }, [router])

  const handleCloseClick = useCallback(() => {
    router.push("/tabs/home", 'forward')
  }, [router])

  const handleMetadataLoaded = useCallback((event: VideoPlayerEvent) => {
    if (videoPlayerRef.current) {
      videoPlayerRef.current.seek(event.item.currentTime)
      event.item.resumed = true
    }
  }, [])

  const handleVideoEnded = useCallback(async (event: VideoPlayerEvent) => {
    console.log("ended", JSON.stringify(event))

    await removeVideoTime(deviceUUID, event.itemId)

    if (currentDirectory?.items) {
      const nextIndex = selectedIndex + 1

      if (nextIndex < currentDirectory.items.length) {
        const nextItem = currentDirectory.items[nextIndex]

        if (!nextItem.isDirectory) {
          setSelectedIndex(nextIndex)
        } else {
          setShowVideo(false)
          setSelectedIndex(-1)
        }
      } else {
        setShowVideo(false)
        setSelectedIndex(-1)
      }
    }
  }, [deviceUUID, currentDirectory, selectedIndex])

  const delay = async (seconds: number) => {
    const ms = seconds * 1000
    return new Promise( resolve => setTimeout(resolve, ms) );
  }

  const handleVideoClose = useCallback(async () => {
    if (videoPlayerRef.current) {
      videoPlayerRef.current.pause()
    }

    setShowVideo(false)
    
    await updateVideoTime(deviceUUID, appState?.videoTimes || [])

    if (itemId) {
      router.push(`/Media/${deviceUUID}/${directoryId}`, 'none')
    }
  }, [deviceUUID, appState, itemId])


  const handleVideoTimeUpdate = useCallback((event: VideoPlayerEvent) => {
    const currentSecond = Math.floor(event.currentTime)

    if (
      currentSecond % 10 === 0 &&
      lastSavedSecondRef.current !== currentSecond
    ) {
      lastSavedSecondRef.current = currentSecond

      if (appState) {
        const updatedTimes = appState.videoTimes.filter(vt => vt.id !== event.itemId)
        updatedTimes.push(event.item)
        updateVideoTime(deviceUUID, updatedTimes)
      }
    }
  }, [deviceUUID, appState, updateVideoTime])

  const handleVideoPlay = useCallback((event: VideoPlayerEvent) => {
    console.log("play", JSON.stringify(event))
  }, [])

  const handleVideoPause = useCallback((event: VideoPlayerEvent) => {
    console.log("paused", JSON.stringify(event))
  }, [])

  const handleVolumeChange = useCallback((event: VideoPlayerEvent) => {
    console.log("volume change", JSON.stringify(event))
  }, [])

  return {
    deviceUUID,
    appState,
    currentDirectory,
    showVideo,
    showResumeModal,
    selectedIndex,
    videoPlayerRef,
    setShowResumeModal,
    handleRefresh,
    handleResume,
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
    setCurrentDirectory,
    browseDirectory
  }
}