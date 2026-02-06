import AppState from "../../types/AppState";
import { Device } from "../../types/Device";

class MockAppStateService {
    private static appState: AppState = { devices: [], remoteTabIndex: 2, videoTimes: [] };

    constructor() {
        // Initialize with a mock paired device
        
    }

    public static async setAppState(appState: AppState): Promise<void> {
        this.appState = appState;
    }

    public static async getAppState(): Promise<AppState> {
        return this.appState;
    }

    public static async addUpdateDevice(device: Device): Promise<void> {
        this.appState.devices.push(device);
    }

    public static async setRemoteTabIndex(remoteTabIndex: number): Promise<void> {
        this.appState.remoteTabIndex = remoteTabIndex;
    }

    public static async getRemoteTabIndex(): Promise<number> {
        return this.appState.remoteTabIndex;
    }
}

export default MockAppStateService;