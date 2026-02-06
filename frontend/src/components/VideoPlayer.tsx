import { useRef, useEffect, useState } from "react"
import React, { useImperativeHandle, forwardRef } from 'react';
import { MediaItem } from "../types/MediaServer/MediaItem"
import { IonIcon, IonImg } from "@ionic/react"
import { closeOutline, desktop, playCircle } from "ionicons/icons"
import Marquee from 'react-fast-marquee'
import { isPlatform } from '@ionic/react';
import videojs from 'video.js';
import 'video.js/dist/video-js.css';

import './VideoPlayer.css'
import ActivityIndicator from "./ActivityIndicator";
import { useApi } from '../hooks/useApi'

export interface VideoPlayerEvent {
  item: MediaItem,
  itemId: string,
  thumbnailUrl: string
  currentTime: number
  currentTimeFomatted: string
  duration: number
  durationFormatted: string
  percentage: number
  remaining: number
  remainingFormatted: string
  src: string
  title: string
  muted: boolean
  paused: boolean
}

export interface VideoPlayerMethods {
  seek: (seconds: number) => void;
  setMute: (mute: boolean) => void;
  setVolume: (volume: number) => void;
  pause: () => void;
  play: () => void;
  setSelectedIndex: (int: number) => void;
}

interface VideoPlayerProps {
  items: MediaItem[] | undefined
  selectedIndex: number
  autoPlay?: boolean
  onClose: () => void
  onEnded?: (event: VideoPlayerEvent) => void
  onTimeUpdate?: (event: VideoPlayerEvent) => void
  onPlay?: (event: VideoPlayerEvent) => void
  onPause?: (event: VideoPlayerEvent) => void
  onVolumeChange?: (event: VideoPlayerEvent) => void
  onMetadataLoaded?: (event: VideoPlayerEvent) => void
}

const formatSeconds = (totalSeconds: number): string => {
  const hours = Math.floor(totalSeconds / 3600);
  const minutes = Math.floor((totalSeconds % 3600) / 60)
  const seconds = Math.floor(totalSeconds % 60)

  const formattedHours = String(hours).padStart(2, '0')
  const formattedMinutes = String(minutes).padStart(2, '0')
  const formattedSeconds = String(seconds).padStart(2, '0')

  return `${formattedHours}:${formattedMinutes}:${formattedSeconds}`
}

export const VideoPlayer = forwardRef<VideoPlayerMethods, VideoPlayerProps>(({
    items = [],
    selectedIndex = -1,
    autoPlay = true,
    onClose,
    onEnded,
    onTimeUpdate,
    onPlay,
    onPause,
    onVolumeChange,
    onMetadataLoaded
}: VideoPlayerProps, ref) => {
  const videoRef = useRef<HTMLVideoElement>(null)
  const playerRef = useRef<ReturnType<typeof videojs> | null>(null);
  const [currentIndex, setCurrentIndex] = useState(selectedIndex)
  const [isPlaying, setIsPlaying] = useState(true)
  const { logDebug } = useApi()
  // Get current item based on index
  const item = currentIndex >= 0 && currentIndex < items.length ? items[currentIndex] : undefined

  const seek = (seconds: number) => {
    if (videoRef.current) {
      videoRef.current.currentTime = seconds || 0
    }
  }

  const setMute = (mute: boolean) => {
    if (videoRef.current) {
      videoRef.current.muted = mute
    }
  }

  const setVolume = (volume: number) => {
    if (videoRef.current) {
      if (volume > 1) {
        volume = volume / 100
      }
      videoRef.current.volume = volume
    }
  }

  const pause = () => {
    if (videoRef.current) {
      videoRef.current.pause()
    }
  }

  const play = () => {
    if (videoRef.current) {
      videoRef.current.play()
    }
  }

  const setSelectedIndex = (index: number) => {
    if (index >= 0 && index < items.length) {
      setCurrentIndex(index)
    }
  }

  useImperativeHandle(ref, () => ({
    seek,
    setMute,
    setVolume,
    pause,
    play,
    setSelectedIndex
  }));

  // Update current index when selectedIndex prop changes
  useEffect(() => {
    const video = videoRef.current;
    if (!video) return;

    const nextSrc = items[currentIndex]?.url;
    if (!nextSrc) return;

    // 🔥 THIS CHECK IS CRITICAL
    if (video.src !== nextSrc) {
      video.src = nextSrc;
    }

    if (
      selectedIndex >= 0 &&
      selectedIndex < items.length &&
      selectedIndex !== currentIndex
    ) {
      setCurrentIndex(selectedIndex)
    }
  }, [selectedIndex, currentIndex, items.length])
  
  useEffect(() => {
    if (videoRef.current) {
    //   playerRef.current = videojs(videoRef.current, {
    //   controls: true,
    //   autoplay: false,
    //   preload: 'metadata',
    //   fluid: true,
    //   controlBar: {
    //     volumePanel: {
    //       inline: false
    //     },
    //     pictureInPictureToggle: false,
    //     fullscreenToggle: true,
    //     remainingTimeDisplay: false
    //   }
    // });

    }
  }, [])

  const pipActiveRef = useRef(false);
  useEffect(() => {
    const video = videoRef.current;
    if (!video) return;

    const onEnter = () => (pipActiveRef.current = true);
    const onLeave = () => (pipActiveRef.current = false);

    video.addEventListener("enterpictureinpicture", onEnter);
    video.addEventListener("leavepictureinpicture", onLeave);

    return () => {
      video.removeEventListener("enterpictureinpicture", onEnter);
      video.removeEventListener("leavepictureinpicture", onLeave);
    };
  }, []);

  // Handle video element setup and event handlers
  useEffect(() => {
    const video = videoRef.current
    if (!video || !item) return

    logDebug("Setup Video Player")

    const getPlayerState = (): VideoPlayerEvent => {
      const time = Math.round(video.currentTime || 0)
      const timeFormatted = formatSeconds(time)
      const duration = Math.round(video.duration || 0)
      const durationFormatted = formatSeconds(duration)
      const percentage = duration > 0 ? (time / duration) * 100 : 0 
      const remaining = duration - time
      const remainingFormatted = formatSeconds(remaining)
      const muted = video.muted || false
      const paused = video.paused || false
      
      if (item.resumed) {
        item.currentTime = time
      }
      const state: VideoPlayerEvent = {
        item: item,
        itemId: item.id,
        thumbnailUrl: item.thumbnailUrl,
        currentTime: time,
        currentTimeFomatted: timeFormatted,
        duration: duration,
        durationFormatted: durationFormatted,
        percentage: percentage,
        remaining: remaining,
        remainingFormatted: remainingFormatted,
        src: item.url || "",
        title: item.title || "",
        muted: muted,
        paused: paused
      }
      return state
    }

    const handleLoadedMetadata = () => {
      if (onMetadataLoaded) {
        onMetadataLoaded(getPlayerState())
      }
    }

    const handleTimeUpdate = () => {
      if (onTimeUpdate) {
        onTimeUpdate(getPlayerState())
      }
    }

    const handleEnded = () => {
      if (onEnded) {
        onEnded(getPlayerState())
      }
    }

    const handlePlay = () => {
      if (onPlay) {
        setIsPlaying(true)
        onPlay(getPlayerState())
      }
    }

    const handlePause = () => {
      if (onPause) {
        setIsPlaying(false)
        onPause(getPlayerState())
      }
    }

    const handleVolumeChange = () => {
      if (onVolumeChange) {
        onVolumeChange(getPlayerState())
      }
    }

    // Attach event listeners
    video.addEventListener('loadedmetadata', handleLoadedMetadata)
    video.addEventListener('timeupdate', handleTimeUpdate)
    video.addEventListener('ended', handleEnded)
    video.addEventListener('play', handlePlay)
    video.addEventListener('pause', handlePause)
    video.addEventListener('volumechange', handleVolumeChange)

    // Load and play
    video.load()
    if (autoPlay) {
      video.play().catch(() => {})
    }

    // Cleanup function
    return () => {
      video.removeEventListener('loadedmetadata', handleLoadedMetadata)
      video.removeEventListener('timeupdate', handleTimeUpdate)
      video.removeEventListener('ended', handleEnded)
      video.removeEventListener('play', handlePlay)
      video.removeEventListener('pause', handlePause)
      video.removeEventListener('volumechange', handleVolumeChange)
    }
  }, [autoPlay, item])

  const handlePausePlay = async () => {
    if (videoRef.current) {
      if (isPlaying) {
          videoRef.current.pause()
          setIsPlaying(false)
      } else {
        await videoRef.current.play()
        setIsPlaying(true)
      }
    }
  }

  const renderSeperator = (speed: number) => {
    if (item?.mediaType == "audio") {
      return (
        <div>
          <ActivityIndicator height={5} speed={speed} paused={!isPlaying} />
        </div>
      )
    }
  }

  const renderMarquee = (speed: number) => {
    if (item?.mediaType == "audio") {
      return (
        <div style={{display: 'block'}}>
          <ActivityIndicator paused={!isPlaying} height={5} speed={speed}/>
            <Marquee speed={50} play={isPlaying} gradient={true} gradientWidth={50} gradientColor="var(--ion-color-primary)">
              <span style={{marginRight: '50px'}}>{`${item.artist} (${item.album}) ${item.title}`}</span>
            </Marquee>
          <ActivityIndicator paused={!isPlaying} height={5} speed={speed}/>
        </div>
      )
    }
  }

  const isMobile = (): boolean => {
    return /Android|webOS|iPhone|iPad|iPod|BlackBerry|IEMobile|Opera Mini/i.test(window.navigator.userAgent);
  }

  const isDesktop = (): boolean => {
      return !isMobile()
  }

  const getPlayerStyle = (): any => {
    if (item) {
      if (item.mediaType == "audio") {
        return { 'min-width': '300px' }
      } else {
        return { width: '100%', height: '100%' }
      }
    }
  }

  if (!item) {
    return <div className="video-placeholder"></div>
  }

  if (item.mediaType === "video" || item.mediaType === "audio") {
    return (
    <div>
      {!isDesktop() ? (<IonIcon icon={closeOutline} onClick={() => { onClose() }} size="large" /> ) : (<div></div>) }
      <div className="video-player">
        {renderSeperator(20)}
        <video
          ref={videoRef}
          controls
          autoPlay={autoPlay}
          preload="metadata"
          poster={item.thumbnailUrl}
          style={getPlayerStyle()}
        >
          <source src={`${item.url}`} type={item.contentType} />
          Your browser does not support video playback.
        </video>
      </div>
      {renderMarquee(20)}
      </div>
    );
  } else if (item.mediaType === "audio") {
    return (
<div>
  <IonIcon icon={closeOutline} onClick={() => { onClose() }} size="large" />
  <div className="video-player">
    {/* <ActivityIndicator paused={!isPlaying} height={5} speed={20}/> */}
    {/* <div style={{ 
      position: 'relative', 
      cursor: 'pointer' }} onClick={() => handlePausePlay()}>
      <IonImg src={item.thumbnailUrl} />
      {!isPlaying && (
        <div style={{
          position: 'absolute',
          top: 0,
          left: 0,
          width: '100%',
          height: '100%',
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'center',
          backgroundColor: 'rgba(0, 0, 0, 0.3)',
          pointerEvents: 'none'
        }}>
          <IonIcon 
            icon={playCircle} 
            style={{ 
              fontSize: '80px', 
              color: 'white',
              opacity: 0.6
            }} 
          />
        </div>
      )}
    </div> */}
    {renderSeperator(20)}
    <audio
      ref={videoRef} controls preload="metadata" style={{ marginTop: "25px", width: "100%", height: "100%" }}>
      <source src={item.url} type={item.contentType} />
      Your browser does not support video playback.
    </audio>
      {renderMarquee(20)}
  </div>
</div>
    );
  }
})