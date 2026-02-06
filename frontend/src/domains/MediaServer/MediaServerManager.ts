import { EventEmitter } from "../../utils/EventEmitter";
import { MediaServerService } from './MediaServerService';
import { Device } from "../../types/Device/Device";
import { DirectoryInfo } from "../../types/MediaServer/DirectoryInfo";
import { MediaItem } from "../../types/MediaServer/MediaItem";
import { CapacitorHttpClient } from "../../utils/CapacitorHttpClient";
import ConfigRegistry from "../DeviceServices/ConfigRegistry";
// import Authenticator from "../DeviceServices/Authenticator";
// import AppStateService from "../Core/AppStateService";

export class MediaServerManager extends EventEmitter {
    private currentDirectory: DirectoryInfo | undefined = undefined;
    private directoryStack: DirectoryInfo[] = [];
    private mediaServerService: MediaServerService | null = null;
    // private authenticator: Authenticator | null = null;

    constructor(
        private device: Device
    ) {
        super();
    }

    public async initialize(): Promise<void> {
        try {
            const result = ConfigRegistry.getInstance().FindConfiguration(this.device.manufacturer);

            if(result.code !== 200) {
                throw(`config ${result.code} ${result.message}`);
            }
            
            // this.authenticator = new Authenticator(result.config, this.device.ipAddress);
            this.mediaServerService = new MediaServerService(new CapacitorHttpClient(), result.config);
            
            // await this.authenticator?.ensureConnection();
            await this.browseDirectory('0');
        } catch (error) {
            this.emit('error', `Error initializing media server: ${error}`);
        }
    }

    private async ensureAuthenticated(): Promise<void> {
        // await this.authenticator?.ensureConnection();
    }

    public async browseDirectory(id: string): Promise<void> {
        try {
            await this.ensureAuthenticated();

            const items = await this.mediaServerService?.browseDirectory(this.device, id);
            const directoryMetadata = await this.mediaServerService?.getDirectoryMetadata(this.device, id);
            if (id === '0') {
                this.directoryStack = [];
                this.currentDirectory = {
                    id: '0',
                    name: this.device.friendlyName || 'Media Server',
                    path: '/',
                    items: items
                };
            } else {
                const parentDirectory = this.currentDirectory;
                if (parentDirectory && parentDirectory.id !== id) {
                    this.directoryStack.push(parentDirectory);
                }
    
                this.currentDirectory = {
                    id: id,
                    name: directoryMetadata?.name || '',
                    path: `${parentDirectory?.path || '/'}${id}/`,
                    items: items,
                    parent: parentDirectory
                };
            }

            this.emit('browse', this.currentDirectory);
        } catch (error: any) {
            console.log(`ERROR ERROR: ${error.cause.status}`)
            if(error.cause.status === 401 || error.cause.status === 403) {
                // await this.authenticator?.performRefreshToken();
            } else {
                this.emit('error', `Error browsing directory: ${error}`);
            }
        }
    }

    public async resetToRoot(): Promise<void> {
        this.directoryStack = [];
        await this.browseDirectory('0');
    }

    public async navigateToParent(): Promise<void> {
        if (this.directoryStack.length > 0) {
            const parentDirectory = this.directoryStack.pop();
            if (parentDirectory) {
                this.currentDirectory = parentDirectory;
                await this.browseDirectory(parentDirectory.id);
            }
        } else {
            await this.browseDirectory('0');
        }
    }

    public async playMedia(item: MediaItem): Promise<void> {
        if (item && !item.isDirectory) {
            await this.ensureAuthenticated();
            const url = await this.mediaServerService?.getHttpUrl(this.device, item.id);
            if (url) {
                this.emit('play', { ...item, url });
            } else {
                this.emit('error', `Failed to get URL for item: ${item.id}`);
            }
        } else {
            this.emit('error', `Invalid item to play: ${item.id}`);
        }
    }

    public getCurrentDirectory(): DirectoryInfo | undefined {
        return this.currentDirectory;
    }

    public async close(): Promise<void> {
        // await this.authenticator?.close();
    }
}

export default MediaServerManager;