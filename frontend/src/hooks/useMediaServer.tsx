import { useState, useEffect, useCallback, useRef } from 'react'
import { useHistory, useParams } from 'react-router-dom'
import { DirectoryInfo } from '../types/MediaServer/DirectoryInfo'
import { MediaItem } from '../types/MediaServer/MediaItem'
import { MediaPlayerEvent, MediaPlayerMethods } from '../components/MediaPlayer/MediaPlayer'
import { useAppState } from './useAppState'
import { useApi } from './useApi'

export const useMediaServer = (directoryId: string) => {
  const router = useHistory()
  const { appState, updateVideoTime, removeVideoTime } = useAppState()
  const { deviceUUID, itemId } = useParams<{ deviceUUID: string, itemId?: string }>()
  const { browseDirectory } = useApi()

  // Core state
  const [currentDirectory, setCurrentDirectory] = useState<DirectoryInfo | undefined>()
  const [selectedIndex, setSelectedIndex] = useState(-1)
  const [showPlayer, setShowPlayer] = useState(false)
  const [showProgress, setShowProgress] = useState(false)
  const [showResumeModal, setShowResumeModal] = useState(false)
  const [itemUUID, setItemUUID] = useState<string>('')
  
  const playerRef = useRef<MediaPlayerMethods>(null)
  const lastSavedSecondRef = useRef<number | null>(null)

  // Get current item from selected index
  const currentItem = currentDirectory?.items?.[selectedIndex] || null

  // Load directory and merge video times
  useEffect(() => {
    const loadDirectory = async () => {
      if (!deviceUUID) return

      try {
        const response = await browseDirectory(deviceUUID, directoryId)
        const json = await response.json()
        const directory: DirectoryInfo = json.data

        // Merge saved video times into items
        if (appState?.videoTimes && directory.items) {
          const videoTimeMap = new Map(
            appState.videoTimes.map(vt => [vt.id.toString(), vt.currentTime])
          )
          
          directory.items = directory.items.map(item => ({
            ...item,
            currentTime: videoTimeMap.get(item.id.toString()) || item.currentTime || 0
          }))
        }

        setCurrentDirectory(directory)

        // Auto-play if itemId in URL
        if (itemId && directory.items) {
          const item = directory.items.find(i => i.id.toString() === itemId)
          if (item) handleItemClick(item)
        }
      } catch (error) {
        console.error('Failed to load directory:', error)
      }
    }

    loadDirectory()
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [deviceUUID, directoryId]) // Removed appState from dependencies

  // Navigate to item
  const handleItemClick = useCallback((item: MediaItem) => {
    if (item.isDirectory) {
      router.push(`/Media/${deviceUUID}/${item.id}`)
      return
    }

    // Find index of this item
    const index = currentDirectory?.items?.findIndex(i => i.id === item.id) ?? -1
    if (index === -1) return

    // Prepare media item
    item.deviceUUID = deviceUUID
    item.resumed = false
    setSelectedIndex(index)
    setItemUUID(item.uuid)
    setShowProgress(true)
    setShowPlayer(false)

    // Trigger background download
    fetch(item.url, {
      headers: { Range: "bytes=0-1" }
    }).catch(() => {})
  }, [currentDirectory, deviceUUID, router])

  // Handle metadata loaded (seek to saved time and play)
  const handleMetadataLoaded = useCallback((event: MediaPlayerEvent) => {
    if (playerRef.current && event.item.currentTime > 0) {
      playerRef.current.seek(event.item.currentTime)
      event.item.resumed = true
    }
    if (playerRef.current) {
      playerRef.current.play()
    }
  }, [])

  // Reload video when download completes (MKV transcoding)
  const handleDownloadComplete = useCallback(() => {
    if (playerRef.current && currentItem) {
      // Reload the full file now that transcoding is complete
      const muted = playerRef.current.getMute()
      const paused = playerRef.current.getPaused()
      if (!muted) {
        playerRef.current.setMute(true)
      }
      playerRef.current.load(currentItem)
      if (paused) {
        playerRef.current.pause()
      }
      playerRef.current.setMute(muted)
    }
  }, [currentItem])

  // Auto-play next item when current ends
  const handleEnded = useCallback(async (event: MediaPlayerEvent) => {
    await removeVideoTime(deviceUUID, event.itemId)

    if (!currentDirectory?.items) return

    const nextIndex = selectedIndex + 1

    if (nextIndex < currentDirectory.items.length) {
      const nextItem = currentDirectory.items[nextIndex]

      if (!nextItem.isDirectory) {
        setSelectedIndex(nextIndex)
        setItemUUID(nextItem.uuid)
      } else {
        setShowPlayer(false)
        setSelectedIndex(-1)
      }
    } else {
      setShowPlayer(false)
      setSelectedIndex(-1)
    }
  }, [deviceUUID, currentDirectory, selectedIndex, removeVideoTime])

  // Save progress every 10 seconds
  const handleTimeUpdate = useCallback((event: MediaPlayerEvent) => {
    const currentSecond = Math.floor(event.currentTime)

    if (currentSecond % 10 === 0 && lastSavedSecondRef.current !== currentSecond) {
      lastSavedSecondRef.current = currentSecond

      if (appState) {
        const updatedTimes = appState.videoTimes.filter(vt => vt.id !== event.itemId)
        updatedTimes.push(event.item)
        updateVideoTime(deviceUUID, updatedTimes)
      }
    }
   // Preload next item if it needs transcoding
    if (currentDirectory?.items && event.percentage >= 80) {
      const nextIndex = selectedIndex + 1
      const nextItem = currentDirectory.items[nextIndex]

    if (nextItem && !nextItem.isDirectory && nextItem.transcoded === true) {
        // Trigger background download/transcode for next item
        // Use a flag to only trigger once per item
        const preloadKey = `preload_${nextItem.id}`
        if (!sessionStorage.getItem(preloadKey)) {
          sessionStorage.setItem(preloadKey, 'true')
          fetch(`${nextItem.url}?background=true`, {
            headers: { Range: "bytes=0-1" }
          }).catch(() => {})
        }
      }
    }
  }, [deviceUUID, appState, updateVideoTime, currentDirectory, selectedIndex])

  const handleClose = useCallback(async () => {
    if (playerRef.current) {
      playerRef.current.pause()
    }

    setShowPlayer(false)
    setSelectedIndex(-1)
    
    await updateVideoTime(deviceUUID, appState?.videoTimes || [])

    if (itemId) {
      router.push(`/Media/${deviceUUID}/${directoryId}`, 'none')
    }
  }, [deviceUUID, directoryId, itemId, appState, router, updateVideoTime])

  const handleResume = useCallback(async (videoTime: MediaItem) => {
    setShowResumeModal(false)
    await Promise.resolve() // Let modal close

    if (itemId === videoTime.id.toString() && currentDirectory?.items) {
      const index = currentDirectory.items.findIndex(i => i.id.toString() === itemId)
      if (index !== -1) {
        handleItemClick(currentDirectory.items[index])
      }
    } else {
      router.push(`/Media/${videoTime.deviceUUID}/${videoTime.parentId}/${videoTime.id}`)
    }
  }, [itemId, currentDirectory, handleItemClick, router])

  return {
    // State
    currentDirectory,
    currentItem,
    selectedIndex,
    showPlayer,
    showProgress,
    showResumeModal,
    itemUUID,
    playerRef,
    
    // Setters for external control (SSE)
    setShowPlayer,
    setShowProgress,
    setShowResumeModal,
    
    // Handlers
    handleItemClick,
    handleMetadataLoaded,
    handleEnded,
    handleTimeUpdate,
    handleClose,
    handleResume,
    handleDownloadComplete,
    handleRefresh: () => window.location.reload(),
    handleBack: () => router.goBack(),
    handleCloseToHome: () => router.push("/tabs/home")
  }
}