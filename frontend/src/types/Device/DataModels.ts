// TypeScript interfaces matching Python dataclasses

import { DeviceType } from './DeviceType'

export interface SpecVersion {
  major: number | null;
  minor: number | null;
}

export interface Service {
  service_type: string | null;
  service_id: string | null;
  control_url: string | null;
  event_sub_url: string | null;
  scpdurl: string | null;
}

export interface ServiceList {
  service: Service[] | null;
}

export interface Icon {
  mimetype: string | null;
  width: number | null;
  height: number | null;
  depth: number | null;
  url: string | null;
}

export interface IconList {
  icon: Icon[] | null;
}

export interface Application {
    id: string
    name: string
    locale: string
    icon_url: string
}

export interface Device {
  uuid: any;
  type: DeviceType;
  location: string | null;
  ip_address: string | null;
  device_type: string | null;
  pnpx_x_compatible_id: string | null;
  df_x_device_category: string | null;
  dlna_x_dlnadoc: string | null;
  friendly_name: string | null;
  manufacturer: string | null;
  manufacturer_url: string | null;
  model_description: string | null;
  model_name: string | null;
  model_number: string | null;
  model_url: string | null;
  serial_number: string | null;
  udn: string | null;
  icon_list: IconList | null;
  service_list: ServiceList | null;
  sec_product_cap: string | null;
  pnpx_x_hardware_id: string | null;

  applications?: [Application]
}

// Optional: Helper type for API responses
export interface DeviceResponse {
  device: Device;
}

// Optional: Type guards for runtime validation
export function isDevice(obj: any): obj is Device {
  return (
    typeof obj === 'object' &&
    obj !== null &&
    (obj.device_type === null || typeof obj.device_type === 'string')
  );
}

export function isService(obj: any): obj is Service {
  return (
    typeof obj === 'object' &&
    obj !== null &&
    (obj.service_type === null || typeof obj.service_type === 'string')
  );
}

// Optional: Utility to safely access nested properties
export function getServiceTypes(device: Device | null): string[] {
  if (!device?.service_list?.service) {
    return [];
  }
  return device.service_list.service
    .map(s => s.service_type)
    .filter((type): type is string => type !== null);
}

export function getIconUrls(device: Device | null): string[] {
  if (!device?.icon_list?.icon) {
    return [];
  }
  return device.icon_list.icon
    .map(i => i.url)
    .filter((url): url is string => url !== null);
}

// Example usage with fetch:
/*
async function fetchDevice(): Promise<Device> {
  const response = await fetch('http://your-api/device');
  const data: Device = await response.json();
  return data;
}

// Usage
const device = await fetchDevice();
console.log(device.friendly_name); // "65inch Samsung"
console.log(device.model_name);    // "UN65CU7000FXZA"

// Get all service types
const serviceTypes = getServiceTypes(device);
console.log(serviceTypes); // ["urn:schemas-upnp-org:service:RenderingControl:1", ...]

// Get all icon URLs
const icons = getIconUrls(device);
console.log(icons); // ["/icon_SML.jpg", "/icon_LRG.jpg", ...]
*/