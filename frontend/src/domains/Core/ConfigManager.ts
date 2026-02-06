import { ServiceConfig } from '../../types/ServiceConfig/ServiceConfig';
import { Device } from '../../types/Device/Device';
import { RemoteKeys } from '../../types/RemoteKeys';
import { TokenManager } from './TokenManager';

export class ConfigManager {
  constructor(private config: ServiceConfig, private device: Device) {}

  private async buildBaseUrl(): Promise<string> {
    let port = 80;

    if(this.config.port > 0) {
      port = this.config.port;
    } else {
      port = this.device.port || 80;
    }

    const ipAddress = this.device.ipAddress || 'localhost';
    return this.populateTemplate(
      this.config.url, 
      this.config.protocol, 
      ipAddress, 
      port.toString(),
      this.config.name,
      await TokenManager.getToken(this.config) || ''
    );
  }


  public async buildCommandUrl(action: string, key: RemoteKeys): Promise<string> {
    const baseUrl = await this.buildBaseUrl();
    const keyCode = this.getKeyCode(key);

    return this.populateTemplate(action, baseUrl, keyCode);
  }

  public buildWebSocketUrl(token: string): string {
    if (!this.config.url) {
      throw new Error('WebSocket URL template is not defined in the config');
    }
    return this.populateTemplate(
      this.config.url,
      this.config.protocol,
      this.device.ipAddress || '',
      this.config.port.toString(),
      this.config.name,
      token
    );
  }

  public buildCommandPayload(action: string, key: RemoteKeys): string {
    if (!this.config.commandTemplate) {
      throw new Error('Command template is not defined in the config');
    }
    const keyCode = this.getKeyCode(key);
    if (this.config.commandPayloadFormat === 'json') {
      return this.populateTemplate(
        this.config.commandTemplate,
        this.config.commandMethod,
        action,
        keyCode
      );
    } else if (this.config.commandPayloadFormat === 'xml') {
      return this.populateTemplate(
        this.config.commandTemplate,
        action,
        keyCode
      );
    } else if (this.config.commandPayloadFormat === 'method') {
      return `${action}_${keyCode}`;
    } else {
      return keyCode;
    }
  }

  public getHeaders(): Record<string, string> {
    return this.config.browseRequest?.headers || {};
  }

  public getKeyCode(key: RemoteKeys): string {
    const keyMap = this.config.map?.find((x) => x.remote === RemoteKeys[key]);
    if (keyMap && this.config.keys) {
      const keyCode = keyMap.keys.map(k => this.config.keys?.[k]).find(Boolean);
      if (keyCode) return keyCode;
    }
    throw new Error(`Key code not found for remote key: ${RemoteKeys[key]}`);
  }

  private populateTemplate(template: string, ...values: any[]): string {
    return template.replace(/\{(\d+)\}/g, (match, index) => values[parseInt(index)] || '');
  }
}