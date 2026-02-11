import { forwardRef } from "react"
import { AudioPlayer } from "../AudioPlayer/AudioPlayer"
import { VideoPlayer } from "../VideoPlayer/VideoPlayer"
import { MediaItem } from "../../types/MediaServer/MediaItem"

export interface MediaPlayerEvent {
    item: MediaItem
    itemId: string
    thumbnailUrl: string
    currentTime: number
    currentTimeFormatted: string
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

export interface MediaPlayerMethods {
    seek: (seconds: number) => void
    setMute: (mute: boolean) => void
    getMute: () => boolean
    setVolume: (volume: number) => void
    getPaused: () => boolean
    pause: () => void
    play: () => void
    load: (item: MediaItem) => void
}

export interface MediaPlayerProps {
    items: MediaItem[]
    selectedIndex: number
    autoPlay?: boolean
    onClose: () => void
    onEnded?: (event: MediaPlayerEvent) => void
    onTimeUpdate?: (event: MediaPlayerEvent) => void
    onPlay?: (event: MediaPlayerEvent) => void
    onPause?: (event: MediaPlayerEvent) => void
    onVolumeChange?: (event: MediaPlayerEvent) => void
    onMetadataLoaded?: (event: MediaPlayerEvent) => void
    onPipEnter?: (event: MediaPlayerEvent) => void
    onPipLeave?: (event: MediaPlayerEvent) => void
    onPipResize?: (event: MediaPlayerEvent) => void
}

// Helper function to format time
export function formatTime(seconds: number): string {
    if (isNaN(seconds) || !isFinite(seconds)) return "0:00"
    const hours = Math.floor(seconds / 3600)
    const minutes = Math.floor((seconds % 3600) / 60)
    const secs = Math.floor(seconds % 60)
    
    if (hours > 0) {
        return `${hours}:${minutes.toString().padStart(2, '0')}:${secs.toString().padStart(2, '0')}`
    }
    return `${minutes}:${secs.toString().padStart(2, '0')}`
}

// Helper function to create MediaPlayerEvent
export function createMediaPlayerEvent(
    mediaElement: HTMLAudioElement | HTMLVideoElement,
    item: MediaItem
): MediaPlayerEvent {
    const currentTime = mediaElement.currentTime || 0
    const duration = mediaElement.duration || 0
    const percentage = duration > 0 ? (currentTime / duration) * 100 : 0
    const remaining = duration - currentTime

    return {
        item,
        itemId: item.id,
        thumbnailUrl: item.thumbnailUrl || '',
        currentTime,
        currentTimeFormatted: formatTime(currentTime),
        duration,
        durationFormatted: formatTime(duration),
        percentage,
        remaining,
        remainingFormatted: formatTime(remaining),
        src: item.url,
        title: item.title || '',
        muted: mediaElement.muted,
        paused: mediaElement.paused
    }
}

// MediaPlayer component that orchestrates AudioPlayer and VideoPlayer
export const MediaPlayer = forwardRef<MediaPlayerMethods, MediaPlayerProps>((props, ref) => {
    const { items, selectedIndex } = props
    
    // Get current item from array
    const item = items[selectedIndex]
    if (!item) return null
    
    // Determine if it's audio or video based on contentType
    const isVideo = item.contentType?.startsWith('video/')
    
    // Render the appropriate player component
    if (isVideo) {
        return <VideoPlayer ref={ref} {...props} />
    } else {
        return <AudioPlayer ref={ref} {...props} />
    }
})

MediaPlayer.displayName = "MediaPlayer"