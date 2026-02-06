import { Device } from "./Device/DataModels";
import { MediaItem } from "./MediaServer/MediaItem";

interface AppState {
    clientUUID: string | null;
    remoteTabIndex: number;
    selectedDevice?: Device;
    videoTimes: MediaItem[];
    devices: Device[];
}

export default AppState;