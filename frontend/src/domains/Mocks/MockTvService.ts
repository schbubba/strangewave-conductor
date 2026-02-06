
import { RemoteKeys } from '../../types/RemoteKeys';
import { EventEmitter } from '../../utils/EventEmitter';
import { Device } from '../../types/Device/Device';

class MockTvService extends EventEmitter {

    constructor(private device: Device) {
        super();
    }

    public async ensureConnection(): Promise<void> {
        console.debug('Mock: Connecting to TV...');
        await new Promise(resolve => setTimeout(resolve, 1000)); // Simulate connection delay
        console.debug('Mock: Connected successfully');
}

    public async close(): Promise<void> {
        console.debug('Mock: closing...');
        await new Promise(resolve => setTimeout(resolve, 1000)); // Simulate connection delay
        console.debug('Mock: closed');    
    }

    public async sendCommandPress(key: RemoteKeys): Promise<void> {
        await this.ensureConnection();
        console.debug(`Mock: Sending command: ${key}`);
        // Simulate command delay
        await new Promise(resolve => setTimeout(resolve, 100));
    }

    public async sendCommandDown(key: RemoteKeys): Promise<void> {
        await this.ensureConnection();
        console.debug(`Mock: Sending command start: ${key}`);
        // Simulate command delay
        await new Promise(resolve => setTimeout(resolve, 100));
    }

    public async sendCommandUp(key: RemoteKeys): Promise<void> {
        await this.ensureConnection();
        console.debug(`Mock: Sending command end: ${key}`);
        // Simulate command delay
        await new Promise(resolve => setTimeout(resolve, 100));
    }

    public async connectAndAuthorize(): Promise<void> {
        console.debug('Mock: Connect and Authorize')
        // Simulate connecting 
        await new Promise(resolve => setTimeout(resolve, 100));
    }
}

export default MockTvService;