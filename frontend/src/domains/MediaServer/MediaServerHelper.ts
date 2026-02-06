import { MediaServerInfo } from '../../types/MediaServer/MediaServerInfo';
import { MediaItem } from '../../types/MediaServer/MediaItem';
import { ServiceConfig } from '../../types/ServiceConfig';

export class MediaServerHelper {
  static parseDeviceInfo(xmlString: string, config: ServiceConfig): MediaServerInfo {
    const parser = new DOMParser();
    const xmlDoc = parser.parseFromString(xmlString, 'text/xml');
    const deviceElement = xmlDoc.querySelector('device');
    if (!deviceElement) {
      throw new Error('Device element not found in XML');
    }

    const getElementText = (tagName: string): string => {
      const element = deviceElement.querySelector(tagName);
      return element ? element.textContent || '' : '';
    };

    const contentDirectoryService = Array.from(deviceElement.querySelectorAll('service'))
      .find(service => service.querySelector('serviceType')?.textContent?.includes('ContentDirectory'));

    if (!contentDirectoryService) {
      throw new Error('ContentDirectory service not found');
    }

    const controlURL = contentDirectoryService.querySelector('controlURL')?.textContent;
    if (!controlURL) {
      throw new Error('Control URL not found for ContentDirectory service');
    }

    return {
      friendlyName: getElementText('friendlyName'),
      manufacturer: getElementText('manufacturer'),
      modelName: getElementText('modelName'),
      contentDirectoryControlURL: controlURL,
    };
  }

  static parseDirectoryContents(xmlString: string, parserConfig: ServiceConfig['responseParser']): MediaItem[] {
    const parser = new DOMParser();
    const xmlDoc = parser.parseFromString(xmlString, 'text/xml');
    const result = xmlDoc.querySelector(parserConfig?.resultPath || 'Result');

    if (!result || !result.textContent) {
      throw new Error('Invalid SOAP response: missing Result element');
    }

    const contentsXml = parser.parseFromString(result.textContent, 'text/xml');
    let items = Array.from(contentsXml.querySelectorAll(`${parserConfig?.containerPath || 'container'}, ${parserConfig?.itemPath || 'item'}`));

    // Fix for the problematic line
    const idField = parserConfig?.fields.id || '@id';
    items = [...new Map(items.map(item => [
      item.getAttribute(idField.startsWith('@') ? idField.slice(1) : idField) || item.getAttribute('id') || '',
      item
    ])).values()];

    let mediaItems = items.map(item => this.parseItem(item, parserConfig));

    return mediaItems.filter(item => !item.title.startsWith('#--'));
  }

  static parseDirectoryMetadata(xmlString: string, parserConfig: ServiceConfig['responseParser']): { id: string, name: string } {
    const parser = new DOMParser();
    const xmlDoc = parser.parseFromString(xmlString, 'text/xml');
    const result = xmlDoc.querySelector(parserConfig?.resultPath || '');

    if (!result || !result.textContent) {
      throw new Error('Invalid SOAP response: missing Result element');
    }

    const contentsXml = parser.parseFromString(result.textContent, 'text/xml');
    const container = contentsXml.querySelector(parserConfig?.containerPath || '');

    if (!container) {
      throw new Error('Container element not found in metadata');
    }

    return {
      id: container.getAttribute(parserConfig?.fields.id.replace('@', '') || '') || '',
      name: container.querySelector(parserConfig?.fields.title || '')?.textContent || 'Unknown Directory'
    };
  }

  static extractHttpUrl(xmlString: string, parserConfig: ServiceConfig['responseParser']): string | null {
    const parser = new DOMParser();
    const xmlDoc = parser.parseFromString(xmlString, 'text/xml');
    const result = xmlDoc.querySelector(parserConfig?.resultPath || '');

    if (!result || !result.textContent) {
      throw new Error('Invalid SOAP response: missing Result element');
    }

    const itemXml = parser.parseFromString(result.textContent, 'text/xml');
    const resElements = itemXml.querySelectorAll(parserConfig?.fields.res || '');

    let highestQualityMp4Url: string = '';
    let highestBitrate = 0;

    resElements.forEach((res) => {
      const url = res.textContent;
      const protocolInfo = res.getAttribute('protocolInfo');
      const bitrate = parseInt(res.getAttribute('bitrate') || '0', 10);

      if (url && protocolInfo && protocolInfo.includes('video/mp4')) {
        if (bitrate > highestBitrate) {
          highestBitrate = bitrate;
          highestQualityMp4Url = url;
        }
      }
    });

    if (highestQualityMp4Url) {
      const urlParts = highestQualityMp4Url.split('?');
      return urlParts.length > 0 ? urlParts[0] : null;
    }

    return null;
  }

  private static parseItem(item: Element, parserConfig: ServiceConfig['responseParser']): MediaItem {
    const getAttributeOrContent = (field: string | undefined) => {
      if (!field) return '';
      if (field.startsWith('@')) {
        return item.getAttribute(field.slice(1)) || '';
      } else {
        return item.querySelector(field)?.textContent || '';
      }
    };

    const parseThumbnailUrl = (item: Element): string => {
      let thumbnailUrl = '';
      const resElements = item.querySelectorAll(parserConfig?.fields.res || 'res');
      resElements.forEach(res => {
        const protocolInfo = res.getAttribute('protocolInfo') || '';
        if (parserConfig?.thumbnailProtocolInfo?.some(info => protocolInfo.includes(info))) {
          thumbnailUrl = res.textContent || '';
        }
      });

      if (!thumbnailUrl) {
        const albumArtURI = item.querySelector(parserConfig?.fields.albumArtURI || 'upnp\\:albumArtURI');
        if (albumArtURI) {
          thumbnailUrl = albumArtURI.textContent || '';
        }
      }

      return thumbnailUrl;
    };

    const parseMediaUrl = (item: Element): string => {
      let mediaUrl = '';
      const resElements = item.querySelectorAll(parserConfig?.fields.res || 'res');
      resElements.forEach(res => {
        const protocolInfo = res.getAttribute('protocolInfo') || '';
        if (parserConfig?.mediaProtocolInfo?.some(info => protocolInfo.includes(info))) {
          mediaUrl = res.textContent || '';
          return;
        }
      });
      return mediaUrl;
    };

    const isDirectory = item.tagName === (parserConfig?.containerPath || '');

    return {
      id: getAttributeOrContent(parserConfig?.fields.id || ''),
      parentId: getAttributeOrContent(parserConfig?.fields.parentId || '@parentID'),
      title: getAttributeOrContent(parserConfig?.fields.title || '*|title'),
      isDirectory: isDirectory,
      thumbnailUrl: parseThumbnailUrl(item),
      url: isDirectory ? '' : parseMediaUrl(item)
    };
  }
}