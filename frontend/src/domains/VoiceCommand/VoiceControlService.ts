import { SpeechRecognition } from '@capacitor-community/speech-recognition';
import { EventEmitter } from '../../utils/EventEmitter';
import { VoiceCommands } from './VoiceCommand';
import Fuse from 'fuse.js';

export class VoiceControlService extends EventEmitter {
  private isListening: boolean = false;
  private results: string = '';

  constructor() {
    super();
    this.initialize();
  }

  private async initialize() {
    try {
      const { available } = await SpeechRecognition.available();
      if (available) {
        await SpeechRecognition.requestPermissions();
      } else {
        console.error('Speech recognition not available on this device');
      }
    } catch (error) {
      console.error('Error initializing speech recognition:', error);
    }
  }

  async startListening() {
    if (this.isListening) return;

    try {
      this.isListening = true;
      this.results = '';

      SpeechRecognition.addListener('partialResults', (result) => {
        if (result.matches && result.matches.length > 0) {
          this.results = result.matches[0]
          this.emit('results', this.results);
        }
      });

      await SpeechRecognition.start({
        language: 'en-US',
        maxResults: 1,
        prompt: 'Speak now',
        partialResults: true,
      });
      
      this.emit('listeningStarted');
    } catch (error) {
      console.error('Error starting speech recognition:', error);
      this.isListening = false;
    }
  }

  async stopListening() {
    if (!this.isListening) return;

    try {
      await SpeechRecognition.stop();
      this.isListening = false;
      SpeechRecognition.removeAllListeners();
      this.results = '';
      this.emit('listeningStopped');
    } catch (error) {
      console.error('Error stopping speech recognition:', error);
    }
  }

  async processVoiceCommandResults (results: string, voiceCommands: VoiceCommands, executeVoiceCommand: CallableFunction) {
    const allCommands = voiceCommands.getAllCommands();
    if (!results.trim()) {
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
      await executeVoiceCommand(matchedCommand);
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