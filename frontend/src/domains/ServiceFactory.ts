import { isPlatform } from '@ionic/react';
import MockTvService from './Mocks/MockTvService';
import AppStateService from './Core/AppStateService.ts.old';
import MockAppStateService from './Mocks/MockAppStateService';
import { VoiceControlService } from './VoiceCommand/VoiceControlService';
import MockVoiceControlService from './Mocks/MockVoiceControlService';
import { DeviceType } from '../types/Device/DeviceType';
import { Device } from '../types/Device/Device';
import RemoteService from './DeviceServices/RemoteService';

import ConfigRegistry from './DeviceServices/ConfigRegistry';

// export const getTVService = (device: Device, appName: string = "SWRemote") => {
//   if (isPlatform('ios') || isPlatform('android')) {
//     switch(device.type) {
//       case DeviceType.Remote:
//         const result = ConfigRegistry.getInstance().FindConfiguration(device.manufacturer);
//         if(result.code === 200) {
//           return new RemoteService(device, result.config)
//         }
//       default:
//         throw new Error(`Unsupported device type: ${device.type}`);
//     }
//   } else {
//     console.debug('Using MockTvService for web environment');
//     return new MockTvService(device);
//   }
// };

export const getAppStateService = () => {
  if (isPlatform('ios') || isPlatform('android')) {
    return AppStateService;
  } else {
    console.debug('Using MockAppStateService for web environment');
    return AppStateService;
  }
};

// export const getVoiceControlService = () => {
//   if (isPlatform('ios') || isPlatform('android')) {
//     return new VoiceControlService();
//   } else {
//     console.debug('Using MockVoiceControlService for web environment');
//     return new MockVoiceControlService();
//   }
// };

