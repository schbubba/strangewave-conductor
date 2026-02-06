import { ServiceConfig } from '../../types/ServiceConfig/ServiceConfig';
import appleTvConfig from '../../configs/apple-tv.json';
import fireTvConfig from '../../configs/fire-tv.json';
import googleDriveConfig from '../../configs/google-drive.json'
import hisenseConfig from '../../configs/hisense.json';
import rokuConfig from '../../configs/roku.json';
import samsungConfig from '../../configs/samsung.json';
import tclConfig from '../../configs/tcl.json';
import universalMediaServer from '../../configs/universal-media-server.json';
import visioConfig from '../../configs/visio.json';
import windowsMediaServer from '../../configs/windows-media-server.json'

interface RegistryResult {
    code: number;
    message: string;
    config: ServiceConfig;
}

class ConfigRegistry {
    private static instance: ConfigRegistry;
    private configs: ServiceConfig[] = this.getConfigs();

    public static getInstance(): ConfigRegistry {
        if(!ConfigRegistry.instance) {
            return new ConfigRegistry();
        }
        return ConfigRegistry.instance;
    }

    public GetQueries = () => {
        return this.configs.map<string>((x) => { return x.ST || '' });
    }



    public RegisterConfig(jsonConfig: string) {
        const config = JSON.parse(jsonConfig) as ServiceConfig;

        this.configs.push(config);
    }

    public FindConfiguration(manufacturer: string):RegistryResult {
        const config = this.configs.find((x) => manufacturer.toLowerCase().includes(x.manufacturer.toLowerCase()));
        
        if(config) {
            return {
                code: 200,
                message: 'Success',
                config
            };
        }
        return {
            code: 404,
            message: 'Not Found',
            config: new ServiceConfig()
        };
    }

    private getConfigs(): ServiceConfig[] {
        return [
            appleTvConfig,
            fireTvConfig,
            googleDriveConfig,
            hisenseConfig,
            rokuConfig,
            samsungConfig,
            tclConfig,
            universalMediaServer,
            visioConfig,
            windowsMediaServer
        ]  
    }
}

export default ConfigRegistry;