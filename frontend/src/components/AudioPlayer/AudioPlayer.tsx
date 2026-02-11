import { useRef, forwardRef, useImperativeHandle, useEffect } from "react"
import { MediaPlayerMethods, MediaPlayerProps, createMediaPlayerEvent } from "../MediaPlayer/MediaPlayer"

export const AudioPlayer = forwardRef<MediaPlayerMethods, MediaPlayerProps>(({
    items,
    selectedIndex,
    autoPlay = true,
    onClose,
    onEnded,
    onTimeUpdate,
    onPlay,
    onPause,
    onVolumeChange,
    onMetadataLoaded
}, ref) => {
    const mediaRef = useRef<HTMLAudioElement>(null)
    const item = items[selectedIndex]
    const prevIndexRef = useRef<number>(-1)

    // Expose methods to parent via ref
    useImperativeHandle(ref, () => ({
        seek: (seconds: number) => {
            if (mediaRef.current) {
                mediaRef.current.currentTime = seconds
            }
        },
        setMute: (mute: boolean) => {
            if (mediaRef.current) {
                mediaRef.current.muted = mute
            }
        },
        getMute: () => {
            if (mediaRef.current) {
                return mediaRef.current.muted
            } else {
                return false
            }
        },
        setVolume: (volume: number) => {
            if (mediaRef.current) {
                mediaRef.current.volume = volume
            }
        },
        pause: () => {
            if (mediaRef.current) {
                mediaRef.current.pause()
            }
        },
        getPaused: () => {
            if (mediaRef.current) {
                return mediaRef.current.paused
            } else {
                return false
            }
        },
        play: () => {
            if (mediaRef.current) {
                mediaRef.current.play()
            }
        },
        load: (newItem) => {
            if (mediaRef.current) {
                const currentTime = newItem.currentTime || 0
                mediaRef.current.src = newItem.url
                mediaRef.current.load()
                mediaRef.current.currentTime = currentTime
            }
        }
    }), [])

    // Load new item when selectedIndex changes
    useEffect(() => {
        if (mediaRef.current && item && prevIndexRef.current !== selectedIndex) {
            prevIndexRef.current = selectedIndex
            const currentTime = item.currentTime || 0
            mediaRef.current.src = item.url
            mediaRef.current.load()
            if (currentTime > 0) {
                // Wait for metadata to be loaded before seeking
                const handleCanPlay = () => {
                    if (mediaRef.current) {
                        mediaRef.current.currentTime = currentTime
                        mediaRef.current.removeEventListener('canplay', handleCanPlay)
                    }
                }
                mediaRef.current.addEventListener('canplay', handleCanPlay)
            }
        }
    }, [selectedIndex, item])

    // Event handlers
    const handleEnded = () => {
        if (onEnded && mediaRef.current && item) {
            onEnded(createMediaPlayerEvent(mediaRef.current, item))
        }
    }

    const handleTimeUpdate = () => {
        if (onTimeUpdate && mediaRef.current && item) {
            // keep current time synced
            item.currentTime = mediaRef.current.currentTime
            onTimeUpdate(createMediaPlayerEvent(mediaRef.current, item))
        }
    }

    const handlePlay = () => {
        if (onPlay && mediaRef.current && item) {
            onPlay(createMediaPlayerEvent(mediaRef.current, item))
        }
    }

    const handlePause = () => {
        if (onPause && mediaRef.current && item) {
            onPause(createMediaPlayerEvent(mediaRef.current, item))
        }
    }

    const handleVolumeChange = () => {
        if (onVolumeChange && mediaRef.current && item) {
            onVolumeChange(createMediaPlayerEvent(mediaRef.current, item))
        }
    }

    const handleLoadedMetadata = () => {
        if (onMetadataLoaded && mediaRef.current && item) {
            onMetadataLoaded(createMediaPlayerEvent(mediaRef.current, item))
        }
    }

    if (!item) return null

    return (
        <audio
            ref={mediaRef}
            controls
            autoPlay={autoPlay}
            preload="metadata"
            style={{ marginTop: "25px", width: "100%", height: "100%" }}
            onEnded={handleEnded}
            onTimeUpdate={handleTimeUpdate}
            onPlay={handlePlay}
            onPause={handlePause}
            onVolumeChange={handleVolumeChange}
            onLoadedMetadata={handleLoadedMetadata}
        >
            <source src={item.url} type={item.contentType} />
            Your browser does not support audio playback.
        </audio>
    )
})

AudioPlayer.displayName = "AudioPlayer"