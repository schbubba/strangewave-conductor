import { EventEmitter } from '../../utils/EventEmitter';

class MockSpeechService extends EventEmitter {
  private isAvailable: boolean = true;
  private isListening: boolean = false;

  constructor() {
    super();
  }

  async available(): Promise<{ available: boolean }> {
    return { available: this.isAvailable };
  }

  async requestPermissions(): Promise<void> {
  }

  async start(options: { language: string; maxResults: number; prompt: string; partialResults: boolean }): Promise<void> {
    if (this.isListening) {
      throw new Error('Mock: Speech recognition is already running');
    }
    this.isListening = true;

    // Simulate partial results after a short delay
    setTimeout(() => {
      this.emit('partialResults', { matches: ['Mock partial result'] });
    }, 1000);

    // Simulate final result after a longer delay
    setTimeout(() => {
      this.emit('result', { matches: ['Mock final result'] });
      this.isListening = false;
    }, 3000);
  }

  async stop(): Promise<void> {
    if (!this.isListening) {
      throw new Error('Mock: Speech recognition is not running');
    }
    this.isListening = false;
  }

  async getSupportedLanguages(): Promise<{ languages: string[] }> {
    return { languages: ['en-US', 'es-ES', 'fr-FR'] };
  }

  async hasPermission(): Promise<{ permission: boolean }> {
    return { permission: true };
  }

  addListener(eventName: string, listenerFunc: (event: any) => void): Promise<void> {
    super.on(eventName, listenerFunc);
    return Promise.resolve();
  }

  removeAllListeners(): Promise<void> {
    return Promise.resolve();
  }
}

export default MockSpeechService;