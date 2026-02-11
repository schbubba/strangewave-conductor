// sseService.ts

export enum EventTypes {
    intent = 'intent',
    notification = 'notification',
    question = 'question'  // Fixed typo from original
} 

export enum Actions {
    resume_video = 'resume_video',
    download_complete = 'download_complete',
    download_progress = 'download_progress',
    download_status = 'download_status',
    resume = 'resume',
    play = 'play',
    close = 'close'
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
    if (this.eventSource) {
      console.log('sseService: Already connected');
      return;
    }
    
    console.log('sseService: Connecting to:', url);
    this.eventSource = new EventSource(url);
    
    this.eventSource.onopen = () => {
      console.log('sseService: ✓ Connection established');
    };
    
    this.eventSource.onmessage = (event: MessageEvent) => {
      try {
        const message: SSEMessage = JSON.parse(event.data);
        console.log('sseService: Message received:', message);
        
        // Notify listeners for both type and action
        this.notify(message.type, message);
        this.notify(message.action, message);
      } catch (error) {
        console.error('sseService: Failed to parse message:', error);
      }
    };
    
    this.eventSource.onerror = (error: Event) => {
      console.error('sseService: Connection error:', error);
      console.log('sseService: ReadyState:', this.eventSource?.readyState);
    };
  }
  
  subscribe(action: string, callback: Callback): () => void {
    if (!this.listeners.has(action)) {
      this.listeners.set(action, new Set());
    }
    this.listeners.get(action)!.add(callback);
    
    console.log(`sseService: Subscribed to "${action}", total listeners: ${this.listeners.get(action)!.size}`);
    
    // Return unsubscribe function
    return () => {
      const deleted = this.listeners.get(action)?.delete(callback);
      console.log(`sseService: Unsubscribed from "${action}", success: ${deleted}`);
    };
  }
  
  private notify(action: string, message: SSEMessage): void {
    const callbacks = this.listeners.get(action);
    if (callbacks && callbacks.size > 0) {
      console.log(`sseService: Notifying ${callbacks.size} listener(s) for "${action}"`);
      callbacks.forEach(callback => callback(message));
    }
  }
  
  disconnect(): void {
    if (this.eventSource) {
      console.log('sseService: Disconnecting');
      this.eventSource.close();
      this.eventSource = null;
      this.listeners.clear();
    }
  }
  
  isConnected(): boolean {
    return this.eventSource !== null && this.eventSource.readyState === EventSource.OPEN;
  }
  
  getReadyState(): number | null {
    return this.eventSource?.readyState ?? null;
  }
}

export const sseService = new SSEService();