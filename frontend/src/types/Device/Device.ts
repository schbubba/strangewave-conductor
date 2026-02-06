import { Capabilities } from "./Capabilities";
import { ServiceList } from "./ServiceList";
import { ProductCap } from "./ProductCap";
import { DeviceId } from "./DeviceId";
import { DeviceType } from "./DeviceType";

export interface Application {
    id: string
    name: string
    locale: string
    icon_url: string
}

export interface Device {
  type?: DeviceType;
  ipAddress?: string;
  location?: string;
  port?: number;
  usn?: string;
  deviceType: string;
  friendlyName: string;
  manufacturer: string;
  manufacturerURL: string;
  modelDescription: string;
  modelName: string;
  modelNumber: string;
  modelURL: string;
  serialNumber: string;
  udn: string;
  deviceID?: DeviceId;
  ProductCap?: ProductCap;
  serviceList?: ServiceList;
  Capabilities?: Capabilities;

  applications?: [Application];

  lastSeen?: string;
}
