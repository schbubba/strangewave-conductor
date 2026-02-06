import { Preferences } from "@capacitor/preferences";
import { StorageKeys } from "../../types/StorageKeys";
import { RemoteKeys } from "../../types/RemoteKeys";

const generateGUID = () => {
    return 'xxxxxxxx-xxxx-4xxx-yxxx-xxxxxxxxxxxx'.replace(/[xy]/g, function(c) {
      const r = (Math.random() * 16) | 0,
        v = c === 'x' ? r : (r & 0x3) | 0x8;
      return v.toString(16);
    });
  }

export class Key {
    key: RemoteKeys
    id: string = generateGUID();
    delay: number;

    constructor(key: RemoteKeys, delay: number) {
        this.key = key;
        this.delay = delay;
    }
} 

export class VoiceCommand {
    public readonly id: string = generateGUID();
    
    constructor(
        public readonly command: string,
        public readonly keys: Key[],
        public readonly readonly: boolean = false
    ) {}
}

const DEFAULT_COMMANDS: VoiceCommand[] = [
  new VoiceCommand('Power', [new Key(RemoteKeys.power, 100)], true),
  new VoiceCommand('Up', [new Key(RemoteKeys.up, 100)], true),
  new VoiceCommand('Down', [new Key(RemoteKeys.down, 100)], true),
  new VoiceCommand('Left', [new Key(RemoteKeys.left, 100)], true),
  new VoiceCommand('Right', [new Key(RemoteKeys.right, 100)], true),
  new VoiceCommand('Enter', [new Key(RemoteKeys.select, 100)], true),
  new VoiceCommand('Ok', [new Key(RemoteKeys.select, 100)], true),
  new VoiceCommand('Return', [new Key(RemoteKeys.back, 100)], true),
  new VoiceCommand('Back', [new Key(RemoteKeys.back, 100)], true),
  new VoiceCommand('Home', [new Key(RemoteKeys.home, 500)], true),
  new VoiceCommand('Pause', [new Key(RemoteKeys.select, 100)], true),
  new VoiceCommand('Play', [new Key(RemoteKeys.select, 100)], true),
  new VoiceCommand('Volume up', [new Key(RemoteKeys.volume_up, 100)], true),
  new VoiceCommand('Volume down', [new Key(RemoteKeys.volume_down, 100)], true),
  new VoiceCommand('Channel up', [new Key(RemoteKeys.channel_up, 100)], true),
  new VoiceCommand('Channel down', [new Key(RemoteKeys.channel_down, 100)], true),
  new VoiceCommand('Mute', [new Key(RemoteKeys.mute, 100)], true),
  new VoiceCommand('Guide', [new Key(RemoteKeys.guide, 100)], true),
  new VoiceCommand('Source', [new Key(RemoteKeys.source, 100)], true),
  
];

export class VoiceCommands {
  private commands: Map<string, VoiceCommand>;
  
  constructor(initialCommands: VoiceCommand[] = []) {
    this.commands = new Map();

    // Add default commands
    DEFAULT_COMMANDS.forEach(cmd => this.commands.set(cmd.command, cmd));

    // Add initial commands, potentially overwriting defaults if there are conflicts
    initialCommands.forEach(cmd => this.commands.set(cmd.command, cmd));
  }

  async addCommand(key: string, command: string, keys: Key[], readonly: boolean = false): Promise<void> {
    if (!this.commands.has(key) || !this.commands.get(key)!.readonly) {
      const newCommand = new VoiceCommand(command, keys, readonly);
      this.commands.set(key, newCommand);
      await this.saveCommands();
    }
  }

  async removeCommand(key: string): Promise<boolean> {
    const command = this.commands.get(key);
    if (command && !command.readonly) {
      const result = this.commands.delete(key);
      await this.saveCommands();
      return result;
    }
    return false;
  }

  getCommand(key: string): VoiceCommand | undefined {
    return this.commands.get(key);
  }

  getAllCommands(): VoiceCommand[] {
    return Array.from(this.commands.values());
  }

  private async saveCommands(): Promise<void> {
    const customCommands = Array.from(this.commands.values())
      .filter(cmd => !cmd.readonly)
      .map(cmd => ({
        command: cmd.command,
        keys: cmd.keys.map(key => key.key),
        readonly: cmd.readonly
      }));
    
    var json = JSON.stringify(customCommands);
    await Preferences.set({ key: StorageKeys.VOICE_COMMANDS, value: json });
  }

  static async loadCommands(): Promise<VoiceCommands> {
    const savedValue = (await Preferences.get({ key: StorageKeys.VOICE_COMMANDS})).value;
    let savedCommands: VoiceCommand[] = [];

    if (savedValue) {
      const parsedCommands = JSON.parse(savedValue);
      savedCommands = parsedCommands.map((cmd: any) => 
        new VoiceCommand(cmd.command, cmd.keys.map((key: RemoteKeys) => new Key(key, 100)), cmd.readonly)
      );
    }

    return new VoiceCommands(savedCommands);
  }
   
}