import { useState, useEffect, useCallback } from 'react';
import { useApi } from './useApi';
import AppState from '../types/AppState';
import { Device } from '../types/Device/DataModels';
import { MediaItem } from '../types/MediaServer/MediaItem';

interface UseAppStateReturn {
    appState: AppState | null;
    loading: boolean;
    error: Error | null;
    saveAppState: (appState: AppState) => Promise<void>;
    getAppState: (clientUUID: string) => Promise<void>;
    // Convenience methods for common operations
    updateDevice: (device: Device) => Promise<void>;
    removeDevice: (deviceUUID: string) => Promise<void>;
    updateVideoTime: (deviceUUID: string, items: MediaItem[]) => Promise<void>;
    removeVideoTime: (deviceUUID: string, itemId: string) => Promise<void>;
    setRemoteTabIndex: (index: number) => Promise<void>;
}

export const useAppState = (): UseAppStateReturn => {
    const [appState, setAppState] = useState<AppState | null>(null);
    const [loading, setLoading] = useState<boolean>(true);
    const [error, setError] = useState<Error | null>(null);

    const { getApiAppState, saveApiAppState } = useApi()

    // Load app state on mount
    useEffect(() => {
        getAppState();
    }, []);

    const getAppState = useCallback(async () => {
        try {
            setLoading(true);
            setError(null);
            const state = await getApiAppState();
            setAppState(state);
        } catch (err) {
            setError(err instanceof Error ? err : new Error('Failed to load app state'));
        } finally {
            setLoading(false);
        }
    }, []);

    const saveAppState = useCallback(async (state: AppState) => {
        try {
            setError(null);
            await saveApiAppState(state);
            setAppState(state);
        } catch (err) {
            setError(err instanceof Error ? err : new Error('Failed to save app state'));
            throw err;
        }
    }, []);

    // Convenience method: Update or add a device
    const updateDevice = useCallback(async (device: Device) => {
        if (!appState) return;

        const devices = [...appState.devices];
        const index = devices.findIndex(d => d.uuid === device.uuid);

        if (index === -1) {
            devices.push(device)
        } else {
            devices[index] = device;
        }

        await saveAppState({ ...appState, devices });
    }, [appState, saveAppState]);

    // Convenience method: Remove a device
    const removeDevice = useCallback(async (deviceUUID: string) => {
        if (!appState) return;

        const devices = appState.devices.filter(d => d.uuid !== deviceUUID);
        await saveAppState({ ...appState, devices });
    }, [appState, saveAppState]);

    // Convenience method: Update or add video time
    const updateVideoTime = useCallback(async (deviceUUID: string, items: MediaItem[]) => {
        if (!appState) return;

        const videoTimes = [...appState.videoTimes];
        for (const item of items) {
            const index = videoTimes.findIndex(vt => vt.deviceUUID === deviceUUID && vt.id === item.id);

            const videoTime: MediaItem = {
                deviceUUID: deviceUUID,
                parentId: item.parentId,
                isDirectory: item.isDirectory,
                id: item.id,
                currentTime: item.currentTime,
                title: item.title,
                thumbnailUrl: item.thumbnailUrl,
                lastViewed: item.lastViewed,
                resumed: false,
                url: item.url,
                openInNewWindow: item.openInNewWindow
            };

            if (index > -1) {
                videoTimes[index] = videoTime;
            } else {
                videoTimes.push(videoTime);
            }
        }

        await saveAppState({ ...appState, videoTimes });
    }, [appState, saveAppState]);

    // Convenience method: Remove video time
    const removeVideoTime = useCallback(async (deviceUUID: string, itemId: string) => {
        if (!appState) return;

        const videoTimes = appState.videoTimes.filter(
            vt => !(vt.deviceUUID === deviceUUID && vt.id === itemId)
        );
        await saveAppState({ ...appState, videoTimes });
    }, [appState, saveAppState]);

    // Convenience method: Set remote tab index
    const setRemoteTabIndex = useCallback(async (index: number) => {
        if (!appState) return;

        await saveAppState({ ...appState, remoteTabIndex: index });
    }, [appState, saveAppState]);

    return {
        appState,
        loading,
        error,
        saveAppState,
        getAppState,
        updateDevice,
        removeDevice,
        updateVideoTime,
        removeVideoTime,
        setRemoteTabIndex
    };
};