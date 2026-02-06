import { IHttpClient } from '../../utils/IHttpClient';
import { Device } from '../../types/Device/Device';
import { SoapRequestBuilder } from '../../utils/SoapRequestBuilder';
import { BrowsFlags } from '../../utils/Upnp/Requests/BrowseRequest';
import { MediaServerHelper } from './MediaServerHelper';
import { DeviceInfoService } from './DeviceInfoService';
import { ServiceConfig } from '../../types/ServiceConfig/ServiceConfig';
import { DeviceType } from '../../types/Device/DeviceType';

export class MetadataService {
  constructor(
    private httpClient: IHttpClient,
    private deviceInfoService: DeviceInfoService,
    private config: ServiceConfig
  ) {}

  async getDirectoryMetadata(device: Device, directoryId: string): Promise<{ id: string, name: string }> {
    if(device.type === DeviceType.Cloud) {
      return { id: '', name: device.friendlyName };
    }
    const mediaServerInfo = await this.deviceInfoService.getDeviceInfo(device);
    const baseUrl = new URL(device.location || '');
    const controlURL = new URL(mediaServerInfo.contentDirectoryControlURL, baseUrl);
    const soapMessage = SoapRequestBuilder.buildBrowseRequest(
      directoryId, 
      BrowsFlags.BrowseMetadata, 
      this.config,
      '*',
      '0',
      '1'
    );

    try {
      const response = await this.httpClient.post(
        controlURL.toString(),
        soapMessage,
        { 'SOAPAction': `"${this.config.browseRequest?.soapAction}"`, 'Content-Type': 'text/xml; charset=utf-8' }
      );
      
      if (response.status !== 200) {
        throw new Error(`HTTP error! status: ${response.status}, message: ${response.data}`);
      }
      
      return MediaServerHelper.parseDirectoryMetadata(response.data, this.config.responseParser);
    } catch (error) {
      console.error('Error in getDirectoryMetadata:', error);
      throw error;
    }
  }

  async getHttpUrl(device: Device, itemId: string): Promise<string | null> {
    const mediaServerInfo = await this.deviceInfoService.getDeviceInfo(device);
    const baseUrl = new URL(device.location || '');
    const controlURL = new URL(mediaServerInfo.contentDirectoryControlURL, baseUrl);

    const soapMessage = SoapRequestBuilder.buildBrowseRequest(
      itemId, 
      BrowsFlags.BrowseMetadata, 
      this.config,
      '*',
      '0',
      '1'
    );

    try {
      const response = await this.httpClient.post(
        controlURL.toString(),
        soapMessage,
        { 'SOAPAction': `"${this.config.browseRequest?.soapAction}"`, 'Content-Type': 'text/xml; charset=utf-8' }
      );

      if (response.status !== 200) {
        throw new Error(`HTTP error! status: ${response.status}, message: ${response.data}`);
      }

      return MediaServerHelper.extractHttpUrl(response.data, this.config.responseParser);
    } catch (error) {
      console.error('Error in getHttpUrl:', error);
      return null;
    }
  }
}