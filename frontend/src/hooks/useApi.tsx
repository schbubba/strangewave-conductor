import AppState from "../types/AppState"
import { RemoteKeys } from "../types/RemoteKeys"
import { useClient } from "../domains/ClientContext"

export interface ErrorLogPayload {
  message: string
  source?: string
  lineno?: number
  colno?: number
  stack?: string
  name?: string
  reason?: unknown
  userAgent: string
  url: string
  timestamp: string
}

interface Payload {
    uuid: string
    intent: string
    parameters: any
}

interface UseApiReturn {
    saveApiAppState: (appstate: AppState) => Promise<Response>
    getApiAppState: () => Promise<AppState>
    browseDirectory: (uuid: string, objectId: string) => Promise<Response>
    sendTranscript: (uuid: string, text: string) => Promise<Response>
    sendKey: (uuid: string, key: RemoteKeys) => Promise<Response>
    launchApp: (uuid: string, app_id: string) => Promise<Response>
    sendCommand: (payload: Payload) => Promise<Response>
    getDevices: () => Promise<Response>
    handshake: () => Promise<string>
    logError: (message: unknown, source?: unknown, lineno?: unknown, colno?: unknown, error?: unknown) => Promise<void>
    logDebug: (message: string) => Promise<void>
}

export const useApi = (): UseApiReturn => {
    var isLoggingError = false
    const base_url = "/api/v1"
    const headers = { 'Content-Type': 'application/json' }


    const saveAppState = async (appState: AppState): Promise<Response> => {
        const url = `${base_url}/state`
        const payload = { app_state: appState }
        const response = await fetch(url, {
            method: "POST",
            headers: headers,
            body: JSON.stringify(payload)
        })
        return response
    }

    const getAppState = async (): Promise<AppState> => {
        const url = `${base_url}/state`
        const response = await fetch(url, {
            method: "GET",
            headers: headers
        })
        const json = await response.json()
        const data = json.message
        const appState = data.app_state
        return appState
    }

    const browseDirectory = async (uuid: string, objectId: string): Promise<Response> => {
        const name = "browse_directory"
        const payload: Payload = { uuid: uuid, intent: name, parameters: { ObjectID: objectId } }
        return await sendCommand(payload)
    }

    const sendTranscript = async (uuid: string, text: string): Promise<Response> => {
        const url = `${base_url}/devices/${uuid}/intent`
        const payload = { uuid: uuid, intent: "parse_transcript", parameters: [text] }
        const response = await fetch(url, {
            method: "POST",
            headers: headers,
            body: JSON.stringify(payload)
        })
        return response
    }

    const sendKey = async (uuid: string, key: RemoteKeys): Promise<Response> => {
        const name = "send_key"
        const payload: Payload = { uuid: uuid, intent: name, parameters: [RemoteKeys[key]] }
        return await sendCommand(payload)
    }

    const launchApp = async (uuid: string, app_id: string): Promise<Response> => {
        const name = "launch_app"
        const payload: Payload = { uuid: uuid, intent: name, parameters: app_id }
        return await sendCommand(payload)
    }

    const sendCommand = async (payload: Payload): Promise<Response> => {
        const url = `${base_url}/devices/${payload.uuid}/intent`
        const response = await fetch(url, {
            method: "POST",
            headers: headers,
            body: JSON.stringify(payload)
        })
        return response
    }

    const getDevices = async (): Promise<Response> => {
        const url = `${base_url}/devices`
        return await fetch(url, { headers: headers })
    }

    const handshake = async (): Promise<string> => {
        const url = `${base_url}/handshake`
        const response = await fetch(url, {
            method: "POST",
            headers: headers
        })
        const json = await response.json()
        const data = json.message

        return data.client_id
    }

    const logDebug = async (message: any) => {
    const url = `${base_url}/debug`;
    const payload = { "message": message }
    await fetch(url, {
        method: "POST",
        headers,
        body: JSON.stringify(payload),
        keepalive: true, // 🔥 IMPORTANT for Safari + PiP
    });
    };


    const logError = async (message: unknown, source?: unknown, lineno?: unknown, colno?: unknown, error?: unknown) => {
        const url = `${base_url}/error`

        if (isLoggingError) return
        
        isLoggingError = true

        let payload: ErrorLogPayload = {
            message: "Unknown error",
            userAgent: navigator.userAgent,
            url: window.location.href,
            timestamp: new Date().toISOString()
        }

        if (error instanceof PromiseRejectionEvent) {
            payload.message =
            typeof error.reason === "string"
                ? error.reason
                : error.reason?.message ?? "Unhandled promise rejection"

            payload.reason = error.reason
            error.preventDefault()
        }

        else if (error instanceof Error) {
            payload.message = error.message
            payload.stack = error.stack
            payload.name = error.name
        }
        else {
            payload.message = String(message)
        }

        payload.source = typeof source === "string" ? source : undefined
        payload.lineno = typeof lineno === "number" ? lineno : undefined
        payload.colno = typeof colno === "number" ? colno : undefined

        console.log("Error payload:", payload)

        try {
            const response = await fetch(url, {
            method: "POST",
            headers: headers,
            body: JSON.stringify(payload)
            })

            // Optional: only warn locally
            if (!response.ok) {
            console.warn("Error logging failed:", response.status)
            }
        } catch (err) {
            // 🔕 swallow completely — DO NOT log this
            console.warn("Error logger failed silently")
        } finally {
            isLoggingError = false
        }
    }

    return {
        saveApiAppState: saveAppState,
        getApiAppState: getAppState,
        getDevices,
        handshake,
        logError,
        sendCommand,
        launchApp,
        sendKey,
        browseDirectory,
        sendTranscript,
        logDebug
    }
}