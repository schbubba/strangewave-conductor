import { IHttpClient } from '../../utils/IHttpClient';
import { Device } from '../../types/Device/Device';
import { MediaItem } from '../../types/MediaServer/MediaItem';
import { SoapRequestBuilder } from '../../utils/SoapRequestBuilder';
import { MediaServerHelper } from './MediaServerHelper';
import { DeviceInfoService } from './DeviceInfoService';
import { ServiceConfig } from '../../types/ServiceConfig/ServiceConfig';
import { Fields } from '../../types/ServiceConfig/Fields';
import { Preferences } from '@capacitor/preferences';

export class BrowsingService {
  private tokenKey: string;

  constructor(
    private httpClient: IHttpClient,
    private deviceInfoService: DeviceInfoService,
    private config: ServiceConfig
  ) {

    this.tokenKey = `auth_token_${this.config.id}`;
  }

  async browseDirectory(device: Device, directoryId: string = '0'): Promise<MediaItem[]> {
    const mediaServerInfo = await this.deviceInfoService.getDeviceInfo(device);
    const baseUrl = new URL(device.location || '');
    let controlURL = new URL(mediaServerInfo.contentDirectoryControlURL, baseUrl);

    let requestBody: string | undefined;
    let headers: Record<string, string> = {...this.config.browseRequest?.headers};

    const tokenResponse = await Preferences.get({ key: this.tokenKey });
    const token = tokenResponse.value;

    if (headers['Authorization'] && headers['Authorization'].includes('{TOKEN}')) {
      headers['Authorization'] = headers['Authorization'].replace('{TOKEN}', token || '');
    }

    if (this.config.browseRequest?.method === 'POST') {
      if (this.config.browseRequest.commandPayloadFormat === 'SOAP') {
        requestBody = SoapRequestBuilder.buildBrowseRequest(
          directoryId, 
          this.config.browseRequest?.browseFlag, 
          this.config,
          '*',
          '0',
          '0'
        );
        headers['SOAPAction'] = `"${this.config.browseRequest?.soapAction}"`;
        if (!headers['Content-Type']) {
          headers['Content-Type'] = 'text/xml; charset=utf-8';
        }
      } else if (this.config.browseRequest.commandPayloadFormat === 'JSON') {
        // Implement JSON payload construction here if needed
        throw new Error('JSON payload construction not implemented');
      } else {
        throw new Error(`Unsupported command payload format: ${this.config.browseRequest?.commandPayloadFormat}`);
      }
    } else if (this.config.browseRequest?.method === 'GET') {      
      controlURL = new URL(this.config.browseRequest.template
        .replace('{0}', baseUrl.toString())
        .replace('{1}', directoryId));
    } else {
      throw new Error(`Unsupported browse request method: ${this.config.browseRequest?.method}`);
    }

    try {
      let response;
      if (this.config.browseRequest?.method === 'POST') {
        if (!requestBody) {
          throw new Error('Request body is undefined for POST method');
        }
        response = await this.httpClient.post(controlURL.toString(), requestBody, headers);
      } else {
        response = await this.httpClient.get(controlURL.toString(), headers);
      }

      if (response.status !== 200) {
        throw new Error(`HTTP error! status: ${response.status}, message: ${response.data}`, { cause: response });
      }

      return this.parseResponse(response.data, directoryId, device, headers);
    } catch (error) {
      console.error('Error in browseDirectory:', error);
      throw error;
    }
  }

  private parseResponse(responseData: any, currentDirectoryId: string, device: Device, headers: Record<string, string>): MediaItem[] {
    if (this.config.responseParser?.type === 'xml') {
      return MediaServerHelper.parseDirectoryContents(responseData, this.config.responseParser);
    } else if (this.config.responseParser?.type === 'json') {
      return this.parseJsonResponse(responseData, currentDirectoryId, device, headers);
    } else {
      throw new Error(`Unsupported response parser type: ${this.config.responseParser?.type}`);
    }
  }

  

  private parseJsonResponse(data: any, currentDirectoryId: string, device: Device, headers: Record<string, string>): MediaItem[] {
    const items = this.config.responseParser?.resultPath ? data[this.config.responseParser.resultPath] : data;

    let mappedItems = items.map((item: any) => ({
      id: this.getValueFromPath(item, this.config.responseParser?.fields.id),
      parentId: this.getValueFromPath(item, this.config.responseParser?.fields.parentId),
      title: this.getValueFromPath(item, this.config.responseParser?.fields.title),
      isDirectory: this.getValueFromPath(item, this.config.responseParser?.fields.class) === this.config.responseParser?.isDirectoryValue,
      thumbnailUrl: this.getValueFromPath(item, this.config.responseParser?.fields.albumArtURI),
      url: this.constructUrl(item),
      headers: headers // Assuming you have headers available in the class
    }));

    const allIds = mappedItems.map((item: MediaItem) => item.id);
    const parentIds = mappedItems.flatMap((item: MediaItem) => {
      const parents = item.parentId;
      if (Array.isArray(parents)) {
        return parents;
      } else if (typeof parents === 'string') {
        return [parents];
      }
      return [];
    }).filter((id: string) => id !== undefined && id !== null && id !== '');

    // Assuming `allIds` and `parentIds` are arrays of IDs.
    const rootFolderId = parentIds.find((parentId: any) => !allIds.includes(parentId));

    const folderId = currentDirectoryId === '0' || currentDirectoryId === 'root' 
      ? rootFolderId : currentDirectoryId;

    const filteredItems = mappedItems.filter((item: MediaItem) => {
      const itemParentId = item.parentId;
      let isInCurrentFolder = false;
    
      if (folderId === 'root' || folderId === '0') {
        // For root folder, include items whose parent is not in the list of all item IDs
        if (Array.isArray(itemParentId)) {
          isInCurrentFolder = itemParentId.some(pid => !allIds.includes(pid));
        } else if (typeof itemParentId === 'string') {
          isInCurrentFolder = !allIds.includes(itemParentId);
        } else {
          isInCurrentFolder = true; // Items with no parent are considered root items
        }
      } else {
        // For non-root folders, include items whose parent matches the folderId
        if (Array.isArray(itemParentId)) {
          isInCurrentFolder = itemParentId.includes(folderId);
        } else if (typeof itemParentId === 'string') {
          isInCurrentFolder = itemParentId === folderId;
        }
      }
    
      return isInCurrentFolder;
    });
    
    return filteredItems;
  }

  private constructUrl(item: any): string {
    const urlTemplate = this.config.responseParser?.urlTemplate;
    if (!urlTemplate) {
      return this.getValueFromPath(item, this.config.responseParser?.fields.res) || '';
    }

    return urlTemplate.replace(/{(\w+)}/g, (match, field) => {
      return this.getValueFromPath(item, this.config.responseParser?.fields[field as keyof Fields]) || match;
    });
  }


  private getValueFromPath(obj: any, path?: string): any {
    if (!path) return undefined;
    const parts = path.split('.');
    return parts.reduce((acc, part) => acc && acc[part], obj);
  }
}