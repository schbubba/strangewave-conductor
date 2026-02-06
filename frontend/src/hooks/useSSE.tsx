import { useEffect, useState, useCallback, useRef } from "react";
import { sseService } from '../domains/sseService'

import { useClient } from "../domains/ClientContext";

type EventTypes = 'intent' | 'notification' | 'question';
type Actions = 'resume' | 'play' | 'pause' | 'close';

const useSSE = () => {
  const { clientId } = useClient()

  
  useEffect(() => {
    if (!clientId) return;
    
    console.log('Connecting to SSE with UUID:', clientId);
    if (!clientId || clientId.length == 0) {
      sseService.connect(`/api/v1/events`);
    }
        
    return () => {
      console.log('Disconnecting SSE');
      sseService.disconnect();
    };
  }, []);

  const subscribe = useCallback((callback: (message: any) => void,
  filters?: {
    events?: EventTypes[];
    actions?: Actions[];
  }) => {
    console.log('Subscribing to intent_event');
    const unsubscribe = sseService.subscribe("intent", (message) => {
        console.log('Received event:', message);
        
        // Check clientUUID match
        if (message.data.clientUUID !== clientId) return;
        
        // Apply event type filter
        if (filters?.events && !filters.events.includes(message.type as EventTypes)) return;
        
        // Apply action filter
        if (filters?.actions && !filters.actions.includes(message.action as Actions)) return;
        
        // All filters passed, call the callback
        callback(message);
    });
    
    return unsubscribe;
  }, [clientId]);

  
  return { subscribe };
}


export default useSSE