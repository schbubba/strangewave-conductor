import { EventEmitter } from '../../utils/EventEmitter';
import { Device } from '../../types/Device/Device';
import { ServiceConfig } from '../../types/ServiceConfig/ServiceConfig';
import { RemoteKeys } from '../../types/RemoteKeys';
// import Authenticator from './Authenticator';
import { ConfigManager } from '../Core/ConfigManager';
import { WebSocketManager } from '../Core/WebSocketManager';
// import { WebSocketConnectOptions } from 'capacitor-websocket-plugin';
import { TokenManager } from '../Core/TokenManager';
import { CapacitorHttpClient } from '../../utils/CapacitorHttpClient';

class RemoteService extends EventEmitter {
  // private authenticator: Authenticator;
  private configManager: ConfigManager;
  private webSocketManager: WebSocketManager | null = null;
  private maxRetries = 3;

  constructor(private device: Device, private config: ServiceConfig) {
    super();
    // this.authenticator = new Authenticator(config, device.ipAddress);
    this.configManager = new ConfigManager(config, device);
  }

  public async ensureConnection(): Promise<void> {
    const token = await TokenManager.getToken(this.config);
    if(!token) {
      // const authResult = await this.authenticator.authenticate();
      // if (!authResult.success) {
      //   throw new Error('Authentication failed');
      // } else {
      //   await TokenManager.storeToken(this.config, authResult.token);
      //   await TokenManager.storeRefreshToken(this.config, authResult.refreshToken);
      // }
    }
    
    if (this.config.protocol === 'ws' || this.config.protocol === 'wss') {
      await this.ensureWebSocketConnection();
    }
  }

  public async close(): Promise<void> {
    if (this.webSocketManager) {
      await this.webSocketManager.disconnect();
      this.webSocketManager = null;
    }
  }

  public async sendCommand(action: string, key: RemoteKeys, retryCount = 0): Promise<void> {
    try {
      switch (this.config.protocol) {
        case 'ws':
        case 'wss':
          await this.sendWebSocketCommand(action, key);
          break;
        case 'http':
        case 'https':
          await this.sendHttpCommand(action, key);
          break;
        default:
          throw new Error(`Unsupported protocol: ${this.config.protocol}`);
      }
    } catch (error: any) {
      if (retryCount < this.maxRetries) {
        console.debug(`Retrying command. Attempt ${retryCount + 1} of ${this.maxRetries}`);
        await this.sendCommand(action, key, retryCount + 1);
      } else {
        console.error('Error sending command:', error);
        this.emit('error', `Failed to send command: ${error.message}`);
      }
    }
  }

  public async sendCommandPress(key: RemoteKeys): Promise<void> {
    await this.sendCommand(this.config.keyPress, key);
  }

  public async sendCommandDown(key: RemoteKeys): Promise<void> {
    await this.sendCommand(this.config.keyDown, key);
  }

  public async sendCommandUp(key: RemoteKeys): Promise<void> {
    await this.sendCommand(this.config.keyUp, key);
  }

  private async ensureWebSocketConnection(): Promise<void> {
    if (!this.webSocketManager) {
      const token = await TokenManager.getToken(this.config);
      const url = this.configManager.buildWebSocketUrl(token || '');
      // const connectOptions: WebSocketConnectOptions = {
      //   url: url,
      //   certPassphrase: import.meta.env.VITE_CERTIFICATE_PASSPHRASE,
      //   ignoreInvalidCerts: this.config.ignoreInvalidCertificates
      // };
      // this.webSocketManager = new WebSocketManager(connectOptions);
      //this.setupWebSocketListeners();
      // await this.webSocketManager.connect();
    } else if (!this.webSocketManager.isConnectedToWebSocket()) {
      await this.webSocketManager.connect();
    }
  }

  private setupWebSocketListeners(): void {
    if (this.webSocketManager) {
      // make sure it's closed
      this.webSocketManager.disconnect();
      
      this.webSocketManager.on('message', (data: any) => {
        this.emit('message', data);
      });

      this.webSocketManager.on('disconnected', () => {
        console.debug('WebSocket disconnected');
        this.ensureWebSocketConnection(); // Attempt to reconnect
      });

      this.webSocketManager.on('error', (error: any) => {
        console.error('WebSocket error:', error);
        this.emit('error', `WebSocket error: ${error}`);
      });
    }
  }

  private async sendWebSocketCommand(action: string, key: RemoteKeys): Promise<void> {
    if (this.webSocketManager && this.webSocketManager.isConnectedToWebSocket()) {
      const payload = this.configManager.buildCommandPayload(action, key);
      await this.webSocketManager.send(payload);
    } else {
      throw new Error('WebSocket is not connected');
    }
  }

  private async sendHttpCommand(action: string, key: RemoteKeys): Promise<void> {
    const url = await this.configManager.buildCommandUrl(action, key);
    const token = await TokenManager.getToken(this.config);
    const headers: Record<string, string> = this.configManager.getHeaders();
    if (token) {
      headers['Authorization'] = `Bearer ${token}`;
    }
    
    const client = new CapacitorHttpClient();
    const response = await client.post(url, '', headers);

    if (response.status !== 200) {
      throw new Error(`HTTP request failed with status ${response.status}`);
    }
  }
}

export default RemoteService;