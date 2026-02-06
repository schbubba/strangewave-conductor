import { ResponseHandling } from "./ResponseHandling";


export interface AuthStep {
  type: 'websocket' | 'http' | 'wait' | string;
  action?: 'connect' | 'listen' | 'send' | string;
  payload?: string;
  expectResponse?: boolean;
  timeout?: number;
  responseHandling?: ResponseHandling;
  options?: any;
}
