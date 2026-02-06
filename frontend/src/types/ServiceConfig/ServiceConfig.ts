import { AuthConfig } from "../Auth/AuthConfig";
import { ResponseParser } from "./ResponseParser";

export class ServiceConfig {
    id: string = '';
    integrationType: string = 'Unknown';
    configVersion: string = '1.0';
    configName: string = '';
    ignoreInvalidCertificates: boolean = false;
    protocol: 'none' | 'http' | 'https' | 'ws' | 'wss' | 'adb' | string = 'none';
    port: number = 0;
    name: string = 'Remote';
    manufacturer: string = 'StrangeWave';
    url: string = 'http://localhost';
    service?: string;
    ST?: string;
    keyDown: string = '';
    keyUp: string = '';
    keyPress: string = '';
    commandMethod: string = '';
    commandPayloadFormat: string = '';
    commandTemplate: string = '';
    keys?: { [key: string]: string };
    location?: string;
    map?: Array<{
        remote: string;
        keys: string[];
    }>;
    authentication: AuthConfig = new AuthConfig();

    // New fields for media server configuration
    browseRequest?: {
        headers?: Record<string, string>;
        browseFlag: string;
        soapAction: string;
        method: 'GET' | 'POST' | string;
        template: string;
        commandPayloadFormat?: 'SOAP' | 'JSON' | string;
      };
      responseParser?: ResponseParser;
}

