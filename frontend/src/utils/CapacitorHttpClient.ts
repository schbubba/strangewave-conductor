import { CapacitorHttp } from '@capacitor/core';
import { IHttpClient, IHttpResponse } from './IHttpClient';

export class CapacitorHttpClient implements IHttpClient {

  async get(url: string, headers?: Record<string, string>): Promise<IHttpResponse> {
    const response = await CapacitorHttp.get({ url, headers });
    return {
      status: response.status,
      data: response.data
    };
  }

  async post(url: string, data: string, headers?: Record<string, string>): Promise<IHttpResponse> {
    const response = await CapacitorHttp.post({ url, data, headers });
    return {
      status: response.status,
      data: response.data
    };
  }
}