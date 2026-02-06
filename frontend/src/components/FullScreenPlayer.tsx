import React, { useEffect, useRef } from 'react';
// import { CapacitorVideoPlayer, capExitListener, capVideoListener } from 'capacitor-video-player';
import { Preferences } from '@capacitor/preferences';
import AppStateService from '../domains/Core/AppStateService.ts.old';
import { options } from 'ionicons/icons';

interface capExitListener {
    currentTime: any
}
interface capVideoListener {
    currentTime: any
}

class durationResult {
    value: any
}

const CapacitorVideoPlayer = {
    addListener: (name: string, handler: any) => {},
    removeAllListeners: () => {},
    getDuration: (id: any): durationResult => { return new durationResult() },
    setCurrentTime: (id: any) => {},

    initPlayer: (options: any) => {}
}

interface FullscreenPlayerProps {
    url: string;
    title?: string;
    onExit?: (event: ExitEvent) => void;
    onPause?: (event: PauseEvent) => void;
    onEnded?: (event: EndedEvent) => void;
    time: number;
    headers?: Record<string, string>;
}

export interface ExitEvent extends capExitListener {
    duration: number;
    percent: number;
    currentTime: any;
}

export interface PauseEvent extends capVideoListener {
    duration: number;
    percent: number;
    currentTime: any;
}

export interface EndedEvent extends capVideoListener {
    percent: number;
    currentTime: any;
}

const FullscreenPlayer: React.FC<FullscreenPlayerProps> = (props) => {
    const playerId = 'fullscreen';
    const playerInitializedRef = useRef(false);

    useEffect(() => {
        const setupListeners = () => {
            CapacitorVideoPlayer.addListener('jeepCapVideoPlayerExit', handleExit);
            CapacitorVideoPlayer.addListener('jeepCapVideoPlayerPause', handlePause);
            CapacitorVideoPlayer.addListener('jeepCapVideoPlayerEnded', handleEnded);
        };

        const handleExit = async (event: capExitListener) => {
            let newEvent: ExitEvent = event as ExitEvent;
            const result = await CapacitorVideoPlayer.getDuration({ playerId });
            event.currentTime = Math.round(event.currentTime || 0);
            if (props.onExit) {
                newEvent.duration = result.value;
                if (result.value) {
                    const duration = result.value;
                    const currentTime = event.currentTime || 0;
                    const percent = (currentTime / duration) * 100;
                    newEvent.percent = percent;
                }
                props.onExit(newEvent);
            }
            CapacitorVideoPlayer.removeAllListeners();
        };

        const handlePause = async (event: capVideoListener) => {
            let newEvent: PauseEvent = event as PauseEvent;
            const result = await CapacitorVideoPlayer.getDuration({ playerId });
            event.currentTime = Math.round(event.currentTime || 0);
            if (props.onPause) {
                newEvent.duration = result.value;
                if (result.value) {
                    const duration = result.value;
                    const currentTime = event.currentTime || 0;
                    const percent = (currentTime / duration) * 100;
                    newEvent.percent = percent;
                }
                props.onPause(newEvent);
            }
        };

        const handleEnded = async (event: capVideoListener) => {
            let newEvent: EndedEvent = event as EndedEvent;
            event.currentTime = Math.round(event.currentTime || 0);
            if (props.onEnded) {
                newEvent.percent = 100;
                props.onEnded(newEvent);
            }
        };

        const initializePlayer = async () => {
            if (playerInitializedRef.current) {
                // If player is already initialized, just update the current time
                if (!props.url.startsWith('rtsp://')) {
                    await CapacitorVideoPlayer.setCurrentTime({ 
                        playerId, 
                        seektime: Math.round(props.time) 
                    });
                }
                return;
            }

            const url = props.url;
            await CapacitorVideoPlayer.initPlayer({
                mode: "fullscreen",
                url: url,
                playerId: playerId,
                componentTag: "div",
                title: props.title,
                headers: props.headers
            });

            if (!props.url.startsWith('rtsp://')) {
                await CapacitorVideoPlayer.setCurrentTime({ 
                    playerId, 
                    seektime: Math.round(props.time) 
                });
            }

            playerInitializedRef.current = true;
        };

        setupListeners();
        initializePlayer();

        return () => {
            CapacitorVideoPlayer.removeAllListeners();
        };
    }, [props.url, props.time, props.title, props.onExit, props.onPause, props.onEnded]);

    return <div id={playerId} slot="fixed" />;
};

export default FullscreenPlayer;