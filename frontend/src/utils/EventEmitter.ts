type Listener = (...args: any[]) => void;

export class EventEmitter {
    private events: { [key: string]: Listener[] } = {};
  
    on(event: string, listener: Listener): void {
      if (!this.events[event]) {
        this.events[event] = [];
      }
      this.events[event].push(listener);
    }
  
    off(event: string, listenerToRemove: Listener): void {
      if (!this.events[event]) {
        return;
      }
      this.events[event] = this.events[event].filter(listener => listener !== listenerToRemove);
    }
  
    emit(event: string, ...args: any[]): void {
      if (!this.events[event]) {
        return;
      }
      this.events[event].forEach(listener => listener(...args));
    }
  }