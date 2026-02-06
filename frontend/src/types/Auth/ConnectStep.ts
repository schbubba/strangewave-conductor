import { ResponseHandling } from "./ResponseHandling";


export interface ConnectStep {
  type: 'websocket' | 'http' | string;
  payload: string;
  responseHandling: ResponseHandling;
}
