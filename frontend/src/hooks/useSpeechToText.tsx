import { useRef, useEffect, useState } from 'react';
import { VoiceCommand, VoiceCommands } from '../domains/VoiceCommand/VoiceCommand';
import { useApi } from './useApi';


interface VoiceControlService {
  startListening: (uuid: string) => Promise<void>;
  stopListening: () => Promise<void>;
  getResults: () => string;
  isCurrentlyListening: () => boolean;
  on: (event: string, callback: (results: string) => void) => void;
  processVoiceCommandResults: (
    results: string,
    voiceCommands: VoiceCommands,
    executeCallback: (command: VoiceCommand) => Promise<void>
  ) => Promise<void>;
}


const useSpeechToText = (callback: (success: boolean) => void): VoiceControlService => {
  const recognitionRef = useRef<any>(null);
  const isListeningRef = useRef(false);
  const transcriptRef = useRef('');
  const deviceUUID = useRef('');
  const eventCallbacksRef = useRef<Map<string, Function[]>>(new Map());
  let onVoiceResponse = callback
  const { sendTranscript } = useApi()

  useEffect(() => {
    const SpeechRecognition = 
      (window as any).SpeechRecognition || 
      (window as any).webkitSpeechRecognition;

    if (!SpeechRecognition) {
      console.error('Speech recognition not supported');
      return;
    }

    const recognition = new SpeechRecognition();
    // recognition.continuous = true;
    // recognition.processLocally = true;
    // recognition.interimResults = true;
    // recognition.lang = 'en-US';
      recognition.continuous = false;
      recognition.interimResults = true;
      recognition.lang = "en-US";

    // const grammar =
    //   '#JSGF V1.0; grammar commands; public <command> = ' +
    //   'mute | unmute | set volume | power off | power on | open netflix | open prime video ;';

    // const speechRecognitionList = new webkitSpeechGrammarList();
    // speechRecognitionList.addFromString(grammar, 1);

    recognition.onstart = () => {
      isListeningRef.current = true;
      transcriptRef.current = '';
    };

    recognition.onresult = async (event: any) => {
      let finalTranscript = '';
      for (let i = event.resultIndex; i < event.results.length; i++) {
        const transcript = event.results[i][0].transcript;
        if (event.results[i].isFinal) {
          finalTranscript += transcript + ' ';

          const response = await sendTranscript(deviceUUID.current, finalTranscript)
          if(response.status == 200) {  
            onVoiceResponse(true)
          }
        }
      }

      if (finalTranscript) {
        transcriptRef.current += finalTranscript;
        // Trigger 'results' event callbacks
        const callbacks = eventCallbacksRef.current.get('results') || [];
        callbacks.forEach(cb => cb(transcriptRef.current.trim()));
      }
    };

    recognition.onerror = (event: any) => {
      console.error('Speech recognition error:', event.error);
    };

    recognition.onend = () => {
      isListeningRef.current = false;
    };

    recognitionRef.current = recognition;

    return () => {
      if (recognitionRef.current) {
        try {
          recognitionRef.current.abort();
        } catch (e) {}
      }
    };
  }, []);

  const startListening = async (uuid: string): Promise<(void)> => {
    if (recognitionRef.current && !isListeningRef.current) {
      deviceUUID.current = uuid
      transcriptRef.current = '';
      recognitionRef.current.start();
    }
  };

  const stopListening = async (): Promise<void> => {
    if (recognitionRef.current && isListeningRef.current) {
      recognitionRef.current.stop();
    }
  };

  const getResults = (): string => {
    return transcriptRef.current.trim();
  };

  const isCurrentlyListening = (): boolean => {
    return isListeningRef.current;
  };

  const on = (event: string, callback: (results: string) => void): void => {
    if (!eventCallbacksRef.current.has(event)) {
      eventCallbacksRef.current.set(event, []);
    }
    eventCallbacksRef.current.get(event)?.push(callback);
  };

  const processVoiceCommandResults = async (
    results: string,
    voiceCommands: VoiceCommands,
    executeCallback: (command: VoiceCommand) => Promise<void>
  ): Promise<void> => {
    if (!results || !results.trim()) {
      return;
    }

    const normalizedResults = results.toLowerCase().trim();
    const allCommands = voiceCommands.getAllCommands();
    
    let matchedCommand = allCommands.find(
      cmd => cmd.command.toLowerCase() === normalizedResults
    );

    if (!matchedCommand) {
      matchedCommand = allCommands.find(cmd =>
        normalizedResults.includes(cmd.command.toLowerCase()) ||
        cmd.command.toLowerCase().includes(normalizedResults)
      );
    }

    if (matchedCommand) {
      await executeCallback(matchedCommand);
    }
  };

  return {
    startListening,
    stopListening,
    getResults,
    isCurrentlyListening,
    on,
    processVoiceCommandResults
  };
};

export default useSpeechToText;