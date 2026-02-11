import { useEffect, useState, useCallback, useRef } from "react";
import { sseService } from '../domains/sseService'

import { useClient } from "../domains/ClientContext";

type EventTypes = 'intent' | 'notification' | 'question';
type Actions = 'resume' | 'play' | 'pause' | 'close' | 'download_complete' | 'download_progress' | 'download_status';

const useSSE = (clientId: string | null) => {
  useEffect(() => {
    // FIX: Connect when clientId EXISTS (not when it's empty!)
    if (!clientId) {
      console.log('useSSE: No clientId provided, skipping connection');
      return;
    }
    
    console.log('useSSE: Connecting to SSE with clientId:', clientId);
    
    // Pass clientId as query parameter
    sseService.connect(`/api/v1/events?clientId=${clientId}`);
        
    return () => {
      console.log('useSSE: Disconnecting SSE');
      sseService.disconnect();
    };
  }, [clientId]);

  const subscribe = useCallback((
    callback: (message: any) => void,
    filters?: {
      events?: EventTypes[];
      actions?: Actions[];
    }
  ) => {
    console.log('useSSE: Subscribing with filters:', filters);
    
    const unsubscribers: (() => void)[] = [];
    
    // Subscribe to event types if specified
    if (filters?.events) {
      filters.events.forEach(eventType => {
        const unsubscribe = sseService.subscribe(eventType, (message) => {
          console.log(`useSSE: Received ${eventType} event:`, message);
          
          // Check clientUUID match if provided
          if (message.data?.clientUUID && message.data.clientUUID !== clientId) {
            console.log('useSSE: ClientUUID mismatch, ignoring message');
            console.log(`useSSE: ClientUUID (local): ${clientId}`)
            console.log(`useSSE: ClientUUID (remote): ${message.data?.clientUUID}`)
            return;
          }
          
          // Apply action filter if specified
          if (filters?.actions && !filters.actions.includes(message.action as Actions)) {
            console.log('useSSE: Action filtered out:', message.action);
            return;
          }
          
          callback(message);
        });
        
        unsubscribers.push(unsubscribe);
      });
    }
    
    // Also subscribe to specific actions if specified
    if (filters?.actions) {
      filters.actions.forEach(action => {
        const unsubscribe = sseService.subscribe(action, (message) => {
          console.log(`useSSE: Received action event: ${action}`, message);
          
          // Check clientUUID match if provided
          if (message.data?.clientUUID && message.data.clientUUID !== clientId) {
            console.log('useSSE: ClientUUID mismatch, ignoring message');
            console.log(`useSSE: ClientUUID (local): ${clientId}`)
            console.log(`useSSE: ClientUUID (remote): ${message.data?.clientUUID}`)
            return;
          }
          
          callback(message);
        });
        
        unsubscribers.push(unsubscribe);
      });
    }
    
    // If no filters, subscribe to "intent" by default (backward compatibility)
    if (!filters?.events && !filters?.actions) {
      const unsubscribe = sseService.subscribe("intent", (message) => {
        console.log('useSSE: Received intent event (default):', message);
        
        if (message.data?.clientUUID && message.data.clientUUID !== clientId) {
          console.log('useSSE: ClientUUID mismatch, ignoring message');
          console.log(`useSSE: ClientUUID (local): ${clientId}`)
          console.log(`useSSE: ClientUUID (remote): ${message.data?.clientUUID}`)
          return;
        }
        
        callback(message);
      });
      
      unsubscribers.push(unsubscribe);
    }
    
    // Return combined unsubscribe function
    return () => {
      console.log('useSSE: Unsubscribing from all listeners');
      unsubscribers.forEach(unsub => unsub());
    };
  }, [clientId]);

  
  return { subscribe };
}


export default useSSE;