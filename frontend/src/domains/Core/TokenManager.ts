import { Preferences } from "@capacitor/preferences";
import { ServiceConfig } from "../../types/ServiceConfig/ServiceConfig";

export class TokenManager {

    static async storeToken(config: ServiceConfig, token: string | undefined): Promise<void> {
        const key = `auth_token_${config.id}`;
        await this.setValue(key, token);
    }

    static async storeRefreshToken(config: ServiceConfig, token: string | undefined): Promise<void> {
        const key = `refresh_token_${config.id}`;
        await this.setValue(key, token);
    }

    static async getToken(config: ServiceConfig): Promise<string | null> {
        const key = `auth_token_${config.id}`;
        return await this.getValue(key);
    }

    static async getRefreshToken(config: ServiceConfig): Promise<string | null> {
        const key = `refresh_token_${config.id}`;
        return await this.getValue(key);
    }

    static async clearToken(config: ServiceConfig): Promise<void> {
        const key = `auth_token_${config.id}`;
        this.setValue(key, undefined);
    }

    static async clearRefreshToken(config: ServiceConfig): Promise<void> {
        const key = `refresh_token_${config.id}`;
        this.setValue(key, undefined);
    }

    private static async setValue(key: string, value: string | undefined): Promise<void> {
        if(value) {
            await Preferences.set({ key: key, value: value });
        } else {
            await Preferences.remove({ key: key });
        }
    }

    private static async getValue(key: string): Promise<string | null> {
        const { value } = await Preferences.get({ key: key })
        return value;
    }
}