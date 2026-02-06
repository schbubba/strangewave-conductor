import { AuthStep } from "./AuthStep";
import { ConnectStep } from "./ConnectStep";


export class AuthConfig {
  type: 'token' | 'code' | 'none' | string = 'none';
  steps: AuthStep[] = [];
  tokenRefresh?: {
    interval: number;
    method: 'reconnect' | string;
  };
  connect?: ConnectStep;
}
