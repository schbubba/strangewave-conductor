import { EventEmitter } from '../../utils/EventEmitter';
import { VoiceCommands } from '../VoiceCommand/VoiceCommand';
import Fuse from 'fuse.js';

export class MockVoiceControlService extends EventEmitter {
  private isListening: boolean = false;
  private results: string = '';

  constructor() {
    super();
  }

  async startListening() {
    if (this.isListening) return;

    console.debug('Mock: Starting voice recognition');
    this.isListening = true;
    this.results = '';

    // Simulate receiving partial results
    setTimeout(() => {
      this.results = 'Mock voice command';
      this.emit('results', this.results);
    }, 1000);

    this.emit('listeningStarted');
  }

  async stopListening() {
    if (!this.isListening) return;

    console.debug('Mock: Stopping voice recognition');
    this.isListening = false;
    this.emit('listeningStopped');
  }

  async processVoiceCommandResults(results: string, voiceCommands: VoiceCommands, executeVoiceCommand: CallableFunction) {
    console.debug('Mock: Processing voice command:', results);
    const allCommands = voiceCommands.getAllCommands();

    if (!results.trim()) {
      console.debug('No voice input to process');
      return;
    }

    const fuse = new Fuse(allCommands, {
      keys: ['command'],
      includeScore: true,
      threshold: 0.4,
    });
    const searchResults = fuse.search(results);
    if (searchResults.length > 0) {
      const matchedCommand = searchResults[0].item;
      executeVoiceCommand(matchedCommand);
    } else {
      console.debug('No matching command found');
    }
  }

  isCurrentlyListening() {
    return this.isListening;
  }

  getResults() {
    return this.results;
  }
}

export default MockVoiceControlService;