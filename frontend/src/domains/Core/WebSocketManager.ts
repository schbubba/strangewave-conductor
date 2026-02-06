import { WebSocketPlugin, WebSocketConnectOptions, WebSocketEvent } from 'capacitor-websocket-plugin';
import { EventEmitter } from '../../utils/EventEmitter';

export class WebSocketManager extends EventEmitter {
  private webSocket = WebSocketPlugin;
  private isConnected: boolean = false;

  constructor(private connectOptions: WebSocketConnectOptions) {
    super();
  }

  public async connect(): Promise<void> {
    if (!this.isConnected) {
      try {
        await WebSocketPlugin.connect(this.connectOptions);
        this.webSocket = WebSocketPlugin;
        this.isConnected = true;
        this.setupEventListeners();
        this.emit('connected');
      } catch (error) {
        console.error('WebSocket connection error:', error);
        this.emit('error', error);
      }
    }
  }

  public async disconnect(): Promise<void> {
    if (this.isConnected) {
      WebSocketPlugin.removeAllListeners();
      await WebSocketPlugin.close();
      this.isConnected = false;
      this.emit('disconnected');
    }
  }

  public async send(message: string): Promise<void> {
    if (this.isConnected) {
      try {
        await WebSocketPlugin.send({ message });
      } catch (error) {
        console.error('Error sending WebSocket message:', error);
        this.emit('error', error);
      }
    } else {
      throw new Error('WebSocket is not connected');
    }
  }

  public isConnectedToWebSocket(): boolean {
    return this.isConnected;
  }

  private setupEventListeners(): void {
    WebSocketPlugin.addListener('websocketEvent', (event: WebSocketEvent) => {
      switch (event.type) {
        case 'message':
          this.emit('message', event.data);
          break;
        case 'close':
          this.isConnected = false;
          this.emit('disconnected');
          break;
        case 'error':
          console.error('WebSocket error:', event.message);
          this.emit('error', event.message);
          break;
      }
    });
  }
}