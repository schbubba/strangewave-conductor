import { Device } from "../types/Device/DataModels";
import { DeviceType } from "../types/Device/DeviceType";

export const getDeviceType = (device: Device): {deviceType: DeviceType, manufacturer: string} => {
  if(
    device.manufacturer?.toLowerCase().includes('samsung')
    || device.manufacturer?.toLowerCase().includes('roku')
    || device.manufacturer?.toLowerCase().includes('tcl')
  ) {
    return {deviceType: DeviceType.Remote, manufacturer: device.manufacturer};
  }
  if(device.device_type?.toLowerCase().includes('mediaserver')) {
    return {deviceType: DeviceType.MediaServer, manufacturer: 'Universal M'}
  }
  return { deviceType: DeviceType.Unknown, manufacturer: '' };
};