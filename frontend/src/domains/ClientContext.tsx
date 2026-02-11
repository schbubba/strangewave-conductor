// ClientContext.tsx
import { createContext, useCallback, useContext, useEffect } from "react";
import { useApi } from "../hooks/useApi";

type ClientContextType = {
  clientId: string | null;
  setClientId: (id: string) => void;
};

export const ClientContext = createContext<ClientContextType | undefined>(undefined);

export const useClient = () => {
  const ctx = useContext(ClientContext);
  const { handshake } = useApi()
  
  if (!ctx) {
    throw new Error("useClient must be used within ClientProvider");
  }


  useEffect(() => {
    const doHandshake = async () => {
      const client_id = await handshake()
      ctx.setClientId(client_id) 
      console.log(`handshake: ${client_id}`)
    }

    doHandshake()
  }, [])
  return ctx;
};
