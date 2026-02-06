import { IHttpClient } from '../../utils/IHttpClient';
import { Device } from '../../types/Device';
import { MediaServerInfo } from '../../types/MediaServer/MediaServerInfo';
import { MediaServerHelper } from './MediaServerHelper';
import { ServiceConfig } from '../../types/ServiceConfig';
import { DeviceType } from '../../types/Device/DeviceType';

export class DeviceInfoService {
  constructor(
    private httpClient: IHttpClient
  ) {}

  async getDeviceInfo(device: Device): Promise<MediaServerInfo> {
    if(device.type === DeviceType.Cloud)
    {
      return {
        friendlyName: this.config.name,
        manufacturer: this.config.manufacturer,
        modelName: this.config.id,
        contentDirectoryControlURL: this.config.location || ''
      };
    }
    const xmlData = await this.getDeviceXml(device);
    return MediaServerHelper.parseDeviceInfo(xmlData, this.config);
  }

  private async getDeviceXml(device: Device): Promise<string> {
    const url = device?.location;
    if (!url) {
      throw new Error('Device location is not set');
    }

    try {
      const response = await this.httpClient.get(url, { 'Accept': 'text/xml, application/xml' });

      if (response.status !== 200) {
        throw new Error(`HTTP error! status: ${response.status}`);
      }

      return response.data;
    } catch (error) {
      throw new Error(`Failed to fetch device XML: ${error instanceof Error ? error.message : 'Unknown error'}`);
    }
  }
}