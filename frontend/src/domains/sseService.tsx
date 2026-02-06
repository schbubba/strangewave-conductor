// sseService.ts

export enum EventTypes {
    intent,
    notification,
    questoin
} 

export enum Actions {
    resume_video
}

type SSEMessage = {
  type: string;
  action: string;
  data: any;
};

type Callback = (message: SSEMessage) => void;

class SSEService {
  private eventSource: EventSource | null = null;
  private listeners: Map<string, Set<Callback>> = new Map();
  
  connect(url: string): void {
    if (this.eventSource) return;
    
    this.eventSource = new EventSource(url);
    
    this.eventSource.onmessage = (event: MessageEvent) => {
      const message: SSEMessage = JSON.parse(event.data);
      this.notify(message.type, message);
      this.notify(message.action, message);
    };
    
    this.eventSource.onerror = (error: Event) => {
      console.error('SSE error:', error);
    };
  }
  
  subscribe(action: string, callback: Callback): () => void {
    if (!this.listeners.has(action)) {
      this.listeners.set(action, new Set());
    }
    this.listeners.get(action)!.add(callback);
    
    // Return unsubscribe function
    return () => {
      this.listeners.get(action)?.delete(callback);
    };
  }
  
  private notify(action: string, message: SSEMessage): void {
    this.listeners.get(action)?.forEach(callback => callback(message));
  }
  
  disconnect(): void {
    this.eventSource?.close();
    this.eventSource = null;
    this.listeners.clear();
  }
}

export const sseService = new SSEService();