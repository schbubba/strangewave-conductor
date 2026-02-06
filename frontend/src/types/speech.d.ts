// speech.d.ts
interface SpeechGrammarList {
  addFromString(grammar: string, weight?: number): void;
  addFromURI(src: string, weight?: number): void;
  readonly length: number;
}

declare var webkitSpeechGrammarList: {
  prototype: SpeechGrammarList;
  new (): SpeechGrammarList;
};

declare var webkitSpeechRecognition: {
  prototype: SpeechRecognition;
  new (): SpeechRecognition;
};
