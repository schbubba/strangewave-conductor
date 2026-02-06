import { EventEmitter } from '../../utils/EventEmitter';
// import { WebSocketPlugin, WebSocketEvent, WebSocketConnectOptions } from 'capacitor-websocket-plugin';
import { ServiceConfig } from '../../types/ServiceConfig/ServiceConfig';
import { AuthStep } from "../../types/Auth/AuthStep";
import { AuthenticationResult } from "../../types/Auth/AuthenticationResult";
import { OAuth2Client } from '@byteowls/capacitor-oauth2';
import { buildJsonRecursively } from '../../hooks/useBuildJson';
import { CapacitorHttp } from '@capacitor/core';
import { TokenManager } from '../Core/TokenManager';

class Authenticator extends EventEmitter {
  private tokenRefreshTimeout: NodeJS.Timeout | null = null;
  private isAuthenticating: boolean = false;
  private isConnected: boolean = false;
  private isConnecting: boolean = false;
  private certPassphrase: string = import.meta.env.VITE_CERTIFICATE_PASSPHRASE;
  private token: string | undefined = undefined;
  private refreshToken: string | undefined = undefined;
  constructor(private config: ServiceConfig, private host?: string) {
    super();
  }


  async ensureConnection(): Promise<void> {
    if (this.isConnected) {
      return;
    }

    this.token = (await this.getStoredToken()).token || '';

    if (this.isConnecting) {
      while (this.isConnecting) {
        await new Promise(resolve => setTimeout(resolve, 100));
      }
      if (this.isConnected) return;
    }

    this.isConnecting = true;

    try {
      const response = (await this.getStoredToken());
      const storedToken = response.token;
      const storedRefreshToken = response.refreshToken;

      if (storedToken) {
        this.token = storedToken;
      }

      if (storedRefreshToken) {
        this.refreshToken = storedRefreshToken;
      }

      const result = await this.authenticate();
      if (result.success) {
        if (this.config.protocol === 'wss' || this.config.protocol === 'ws') {
          await this.connectWebSocket();
        }
        this.isConnected = true;
        await this.storeToken();
      } else {
        throw new Error('Failed to ensure connection: ' + result.error);
      }
    } catch (error) {
      console.error('Connection error:', error);
      await this.clearToken();
      await this.authenticate();
    } finally {
      this.isConnecting = false;
    }
  }

  public async close(): Promise<void> {
    // WebSocketPlugin.removeAllListeners();
    // await WebSocketPlugin.close();
    this.isConnecting = false;
    this.isConnected = false;
  }

  async performRefreshToken(): Promise<void> {
    if (this.config.authentication.type === 'oauth2') {
      const response = await this.performOauth2RefreshToken();
    } else {
      await this.authenticate();
    }
  }

  async authenticate(): Promise<AuthenticationResult> {
    if (this.isAuthenticating) {
      while (this.isAuthenticating) {
        await new Promise(resolve => setTimeout(resolve, 100));
      }
      return { success: this.isConnected, token: this.token, refreshToken: this.refreshToken };
    }

    this.isAuthenticating = true;

    try {
      if (this.config.authentication?.type === 'none') {
        return { success: true };
      }

      if (this.token) {
        const isValid = await this.validateToken();
        if (isValid) {
          return { success: true, token: this.token, refreshToken: this.refreshToken };
        }
      }

      if (this.config.authentication.type === 'oauth2') {
        return await this.performOAuth2Authentication();
      }

      let token: string | undefined = this.token;

      for (const step of this.config.authentication?.steps) {
        try {
          switch (step.type) {
            case 'websocket':
              token = await this.performWebSocketStep(step, token);
              break;
            case 'http':
              token = await this.performHttpStep(step);
              break;
            case 'wait':
              await this.wait(step.timeout || 5000);
              break;
          }
        } catch (error) {
          return { success: false, error: (error as Error).message };
        }
      }

      if (token) {
        this.token = token;
        await this.storeToken();
        this.scheduleTokenRefresh();
      }

      return { success: !!token, token };
    } finally {
      this.isAuthenticating = false;
    }
  }

  private async storeToken(): Promise<void> {
    await TokenManager.storeToken(this.config, this.token);
    await TokenManager.storeRefreshToken(this.config, this.refreshToken);
  }

  private async clearToken(): Promise<void> {
    await TokenManager.clearToken(this.config);
    await TokenManager.clearRefreshToken(this.config);
  }

  private async validateToken(): Promise<boolean> {
    if (this.config.authentication.type === 'oauth2') {
      const step = this.config.authentication.steps.find(s => s.type === 'oauth2' && s.action === 'authenticate');
      if (step && step.options && step.options.resourceUrl) {
        try {
          const response = await CapacitorHttp.get({
            url: step.options.resourceUrl,
            headers: { 'Authorization': `Bearer ${this.token}` },
          });
          return response.status === 200;
        } catch (error) {
          console.error('OAuth2 token validation failed:', error);
          return false;
        }
      } else {
        console.warn('No resourceUrl found for OAuth2 token validation');
        return false;
      }
    }
  
    return false;
  }

  private async connectWebSocket(): Promise<void> {
    const options = this.getConnectOptions();
    // await WebSocketPlugin.connect(options);
  }

  private getConnectOptions(): any {
  // private getConnectOptions(): WebSocketConnectOptions {
    const url = this.buildWebSocketUrl();
    return {
      url: url,
      certPassphrase: this.certPassphrase,
      ignoreInvalidCerts: true
    };
  }

  private buildWebSocketUrl(): string {
    return this.populateTemplate(
      this.config.url,
      this.config.protocol,
      this.host || '',
      this.config.port.toString(),
      this.config.name,
      this.token || ''
    );
  }

  private async performOAuth2Authentication(): Promise<AuthenticationResult> {
    for (const step of this.config.authentication.steps) {
      if (step.type === 'oauth2' && step.action === 'authenticate') {
        try {
          const response = await this.performOAuth2Step(step);
          if (response?.token) {
            this.token = response.token;
            this.refreshToken = response.refreshToken;
            this.scheduleTokenRefresh();
            return { success: true, token: response.token, refreshToken: response.refreshToken };
          }
        } catch (error) {
          return { success: false, error: (error as Error).message };
        }
      }
    }
    return { success: false, error: 'No OAuth2 authentication step found' };
  }

  private async performOauth2RefreshToken(): Promise<AuthenticationResult> {
    for (const step of this.config.authentication.steps) {
      if (step.type === 'oauth2' && step.action === 'authenticate') {
        if (step.options && this.refreshToken) {
          console.log('WE HAVE OPTIONS AND REFRESH TOKEN')
          try {
            const options = buildJsonRecursively(step.options);
            options.refreshToken = this.refreshToken;
            const response = await OAuth2Client.refreshToken(options);
            this.token = response.access_token;
            this.refreshToken = response.refresh_token || this.refreshToken;
            this.storeToken();
            return { success: true, token: this.token, refreshToken: this.refreshToken };
          } catch (error) {
            console.log(`WE HAVE AN ERROR: ${JSON.stringify(error, null, 2)}`)
            return { success: false, error: (error as Error).message };
          }
        }
      }
    }
    return { success: false, error: 'No OAuth2 authentication step found' };
  }

  private async performOAuth2Step(step: AuthStep): Promise<{ token: string, refreshToken?: string } | undefined> {
    if (step.action === 'authenticate' && step.options) {
      const options = buildJsonRecursively(step.options);
      try {
        const userResponse = await OAuth2Client.authenticate(options);
        const token = userResponse.access_token;
        const refreshToken = userResponse.refresh_token;
        if (token) {
          return { token, refreshToken };
        } else {
          throw new Error('No access token received from OAuth2 authentication');
        }
      } catch (error) {
        console.error('OAuth2 authentication failed:', error);
        throw error;
      }
    }
    this.storeToken();
    return undefined;
  }

  private async performWebSocketStep(step: AuthStep, token?: string): Promise<string | undefined> {
    if (step.action === 'connect') {
      const options = this.getConnectOptions();
      // await WebSocketPlugin.connect(options);
      return token;
    }

    if (step.action === 'wait') {
      await new Promise(resolve => setTimeout(resolve, step.timeout || 0));
      return token;
    }

    if (step.action === 'listen') {
      return new Promise((resolve, reject) => {
        const timeoutId = setTimeout(() => {
          this.cleanupWebSocket();
          reject(new Error('WebSocket listen timeout'));
        }, step.timeout || 30000);

        // WebSocketPlugin.addListener('websocketEvent', (event: WebSocketEvent) => {
        //   if (event.type === 'message' && event.data) {
        //     clearTimeout(timeoutId);

        //     const responseHandling = step.responseHandling;
        //     if (responseHandling) {
        //       try {
        //         const parsedData = this.parseResponse(event.data, responseHandling.type);
        //         if (this.isExpectedEvent(parsedData, responseHandling.eventIdentifier)) {
        //           const newToken = this.extractToken(parsedData, responseHandling.tokenExtraction);
        //           if (newToken) {
        //             this.cleanupWebSocket();
        //             resolve(newToken);
        //           } else {
        //             this.cleanupWebSocket();
        //             reject(new Error('Token not found in response'));
        //           }
        //         } else {
        //           console.warn('Unexpected event:', parsedData);
        //         }
        //       } catch (error) {
        //         this.cleanupWebSocket();
        //         reject(new Error(`Error processing WebSocket response: ${(error as Error).message}`));
        //       }
        //     } else {
        //       this.cleanupWebSocket();
        //       reject(new Error('Response handling not configured'));
        //     }
        //   }
        // });
      });
    }

    if (step.action === 'send') {
      // await WebSocketPlugin.send({ message: step.payload || '' });
      return token;
    }

    throw new Error(`Unknown WebSocket action: ${step.action}`);
  }

  private async cleanupWebSocket(): Promise<void> {
    // WebSocketPlugin.removeAllListeners();
    try {
      // await WebSocketPlugin.close();
    } catch (error) {
      console.error('Error closing WebSocket:', error);
    }
  }

  private async performHttpStep(step: AuthStep): Promise<string | undefined> {
    // Implement HTTP request logic here if needed
    console.warn('HTTP step not implemented');
    return undefined;
  }

  private async wait(timeout: number): Promise<void> {
    return new Promise(resolve => setTimeout(resolve, timeout));
  }

  private parseResponse(data: string, type: string): any {
    switch (type) {
      case 'json':
        return JSON.parse(data);
      case 'xml':
        // Implement XML parsing if needed
        throw new Error('XML parsing not implemented');
      default:
        return data;
    }
  }

  private isExpectedEvent(data: any, eventIdentifier: { field: string, value: string }): boolean {
    return data[eventIdentifier.field] === eventIdentifier.value;
  }

  private extractToken(data: any, tokenExtraction: { type: string, path: string }): string | undefined {
    switch (tokenExtraction.type) {
      case 'jsonPath':
        return this.extractJsonPath(data, tokenExtraction.path);
      case 'xmlPath':
        // Implement XML path extraction if needed
        throw new Error('XML path extraction not implemented');
      default:
        return undefined;
    }
  }

  private extractJsonPath(data: any, path: string): string | undefined {
    const parts = path.split('.');
    let value = data;
    for (const part of parts) {
      if (value && typeof value === 'object' && part in value) {
        value = value[part];
      } else {
        return undefined;
      }
    }
    return typeof value === 'string' ? value : undefined;
  }

  private populateTemplate(template: string, ...values: string[]): string {
    return template.replace(/\{(\d+)\}/g, (match, index) => values[parseInt(index)] || '');
  }

  private scheduleTokenRefresh() {
    if (this.config.authentication.tokenRefresh) {
      if (this.tokenRefreshTimeout) {
        clearTimeout(this.tokenRefreshTimeout);
      }
      this.tokenRefreshTimeout = setTimeout(async () => {
        console.debug('Authenticator: Refreshing token');
        this.isConnected = false;
        await this.ensureConnection();
      }, this.config.authentication.tokenRefresh.interval);
    }
  }

  private async getStoredToken(): Promise<{ token: string | null, refreshToken: string | null}> {
    const token = await  TokenManager.getToken(this.config);
    const refreshToken = await TokenManager.getRefreshToken(this.config);

    return { token: token, refreshToken: refreshToken }
  }


}

export default Authenticator;