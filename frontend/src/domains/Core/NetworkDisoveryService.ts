// import { CapacitorHttp } from '@capacitor/core';
// import { useState, useCallback, useEffect } from 'react';
// // import { NetworkDiscoveryPlugin } from 'capacitor-network-discovery';
// import { NotifyResponse } from '../../types/NotifyResponse';
// import { Device, ServiceList, Service, Capabilities, Capability } from '../../types/Device';
// import { getDeviceType } from '../../utils/DeviceHelper';
// import ConfigRegistry from '../DeviceServices/ConfigRegistry';


// export const NetworkDiscoveryService = () => {
//   const [devices, setDevices] = useState<{ [key: string]: Device }>({});

//   const parseNotify = (response: string): NotifyResponse => {
//     const lines = response.split('\r\n');
//     const notify: NotifyResponse = {};

//     let regex = new RegExp('^([a-zA-Z\\-]+):\\s*(.*)$');
//     lines.forEach(line => {
//       let matches = line.match(regex);
//       if (matches && matches.length > 2) {
//         try {
//           notify[(matches[1] as string).toLowerCase()] = matches[2];
//         } catch(error) {
//           console.error(`ERROR: ${error}`);
//         }
//       }
//     });
//     return notify;
//   };

//   const parseNotifyResponse = (response: string): NotifyResponse => {
//     const lines = response.split('\n');
//     const parsedResponse: NotifyResponse = {};

//     lines.forEach(line => {
//       const [key, ...valueParts] = line.split(':');
//       const value = valueParts.join(':').trim();
//       const normalizedKey = key.trim().toLowerCase();

//       switch(normalizedKey) {
//         case 'host':
//         case 'nt':
//         case 'nts':
//         case 'location':
//         case 'usn':
//         case 'server':
//         case 'cache-control':
//         case 'hue-bridgeid':
//         case 'opt':
//         case '01-nls':
//         case 'ext':
//           parsedResponse[normalizedKey as keyof NotifyResponse] = value;
//           break;
//       }
//     });

//     return parsedResponse;
//   };

//   const getDeviceDescription = async (notify: NotifyResponse): Promise<Device | null> => {
//     if (!notify.location) {
//       console.error('No location URL provided in notify response');
//       return null;
//     }

//     try {
//       const response = await CapacitorHttp.get({ url: notify.location });
//       if (response.status !== 200) {
//         throw new Error(`HTTP error! status: ${response.status}`);
//       }

//       const parser = new DOMParser();
//       const xmlDoc = parser.parseFromString(response.data, "text/xml");

//       const getElementText = (tagName: string): string => 
//         xmlDoc.querySelector(tagName)?.textContent || '';

//       const parseCapabilities = (): Capabilities => {
//         const capabilityElement = xmlDoc.querySelector('Capability');
//         if (!capabilityElement) {
//           return {
//             Capability: { _name: '', _port: '', _location: '', __prefix: '' },
//             __prefix: ''
//           };
//         }

//         const capability: Capability = {
//           _name: capabilityElement.getAttribute('name') || '',
//           _port: capabilityElement.getAttribute('port') || '',
//           _location: capabilityElement.getAttribute('location') || '',
//           __prefix: capabilityElement.prefix || ''
//         };

//         return {
//           Capability: capability,
//           __prefix: xmlDoc.querySelector('Capabilities')?.prefix || ''
//         };
//       };

//       const parseServiceList = (): ServiceList => {
//         const serviceElement = xmlDoc.querySelector('service');
//         if (!serviceElement) {
//           return { service: { serviceType: '', serviceId: '', controlURL: '', eventSubURL: '', SCPDURL: '' } };
//         }

//         const service: Service = {
//           serviceType: getElementText('serviceType'),
//           serviceId: getElementText('serviceId'),
//           controlURL: getElementText('controlURL'),
//           eventSubURL: getElementText('eventSubURL'),
//           SCPDURL: getElementText('SCPDURL')
//         };

//         return { service: service };
//       };

//       const locationUrl = new URL(notify.location);
//       const ipAddress = locationUrl.hostname;
//       const port = parseInt(locationUrl.port, 10) || (locationUrl.protocol === 'https:' ? 443 : 80);

//       const device: Device = {
//         ipAddress,
//         port,
//         location: notify.location,
//         usn: notify.usn,
//         deviceType: getElementText('deviceType'),
//         friendlyName: getElementText('friendlyName'),
//         manufacturer: getElementText('manufacturer'),
//         manufacturerURL: getElementText('manufacturerURL'),
//         modelDescription: getElementText('modelDescription'),
//         modelName: getElementText('modelName'),
//         modelNumber: getElementText('modelNumber'),
//         modelURL: getElementText('modelURL'),
//         serialNumber: getElementText('serialNumber'),
//         udn: getElementText('UDN'),
//         deviceID: {
//           __prefix: xmlDoc.querySelector('deviceID')?.prefix || '',
//           __text: getElementText('deviceID')
//         },
//         ProductCap: {
//           __prefix: xmlDoc.querySelector('ProductCap')?.prefix || '',
//           __text: getElementText('ProductCap')
//         },
//         serviceList: parseServiceList(),
//         Capabilities: parseCapabilities()
//       };

//       const deviceType = getDeviceType(device);
//       device.type = deviceType.deviceType;

//       return device;
//     } catch (error) {
//       console.error('Error fetching device description:', error);
//       return null;
//     }
//   };

//   const startDiscovery = useCallback(async (searchTargets: string[] = []) => {
//     try {
//       searchTargets = ConfigRegistry.getInstance().GetQueries();
//       setDevices({});
//       const result = await NetworkDiscoveryPlugin.startDiscovery({ searchTargets });
//     } catch (err) {
//       console.error('Failed to start discovery:', err);
//       throw err;
//     }
//   }, []);

//   useEffect(() => {
//     const setupDeviceDiscovery = async () => {
//       await NetworkDiscoveryPlugin.addListener('notify', async (data: { response: string }) => {
//         //const parsedResponse = parseNotifyResponse(data.response);
//         const parsedResponse = parseNotify(data.response);
//         if (parsedResponse.location) {
//           const newDevice = await getDeviceDescription(parsedResponse);
//           if (newDevice) {
//             setDevices(prevDevices => {
//               const deviceKey = `${newDevice.ipAddress}:${newDevice.port}`;
              
//               if (prevDevices[deviceKey]) {
//                 // Update the existing device
//                 return {
//                   ...prevDevices,
//                   [deviceKey]: {
//                     ...prevDevices[deviceKey],
//                     ...newDevice,
//                     lastSeen: new Date().toISOString(),
//                   }
//                 };
//               } else {
//                 // If it's a new device, add it
//                 return {
//                   ...prevDevices,
//                   [deviceKey]: {
//                     ...newDevice,
//                     lastSeen: new Date().toISOString(),
//                   }
//                 };
//               }
//             });
//           }
//         }
//       });
//     };
  
//     setupDeviceDiscovery();
  
//     return () => {
//       NetworkDiscoveryPlugin.removeAllListeners();
//     };
//   }, []);

//   const stopDiscovery = useCallback(async () => {
//     try {
//       const result = await NetworkDiscoveryPlugin.stopDiscovery();
//     } catch (err) {
//       console.error('Failed to stop discovery:', err);
//       throw err;
//     }
//     NetworkDiscoveryPlugin.removeAllListeners();
//   }, []);

//   return { devices, startDiscovery, stopDiscovery };
// };

// export default NetworkDiscoveryService;