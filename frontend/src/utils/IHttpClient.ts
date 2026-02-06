export interface IHttpResponse {
    status: number;
    data: any;
  }
  
  export interface IHttpClient {
    get(url: string, headers?: Record<string, string>): Promise<IHttpResponse>;
    post(url: string, data: string, headers?: Record<string, string>): Promise<IHttpResponse>;
  }