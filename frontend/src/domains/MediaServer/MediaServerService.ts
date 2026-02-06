import { IHttpClient } from '../../utils/IHttpClient';
import { Device } from '../../types/Device/Device';
import { MediaItem } from '../../types/MediaServer/MediaItem';
import { MediaServerInfo } from '../../types/MediaServer/MediaServerInfo';
import { DeviceInfoService } from './DeviceInfoService';
import { BrowsingService } from './BrowsingService';
import { MetadataService } from './MetadataService';
import { ServiceConfig } from '../../types/ServiceConfig/ServiceConfig';

export class MediaServerService {
  private deviceInfoService: DeviceInfoService;
  private browsingService: BrowsingService;
  private metadataService: MetadataService;

  constructor(
    private httpClient: IHttpClient
  ) {
    this.deviceInfoService = new DeviceInfoService(httpClient);
    this.browsingService = new BrowsingService(httpClient, this.deviceInfoService);
    this.metadataService = new MetadataService(httpClient, this.deviceInfoService);
  }

  async getDeviceInfo(device: Device): Promise<MediaServerInfo> {
    return await this.deviceInfoService.getDeviceInfo(device);
  }

  async browseDirectory(device: Device, directoryId: string = '0'): Promise<MediaItem[]> {
    try {
      return await this.browsingService.browseDirectory(device, directoryId);
    } catch(error) {
      throw error;
    }
  }

  async getDirectoryMetadata(device: Device, directoryId: string): Promise<{ id: string, name: string }> {
    return await this.metadataService.getDirectoryMetadata(device, directoryId);
  }

  async getHttpUrl(device: Device, itemId: string): Promise<string | null> {
    return await this.metadataService.getHttpUrl(device, itemId);
  }
}

export default MediaServerService;