import { useEffect, useRef } from "react";
import { useApi } from "./useApi";

export function useDebugState<T>(
  name: string,
  value: T,
  options?: {
    pipActive?: boolean;
    enabled?: boolean;
  }
) {
  const prev = useRef<T>(value);
  const { logDebug } = useApi();

  useEffect(() => {
    if (!options?.enabled) return;
    if (prev.current === value) return;

    const payload = {
      name,
      prev: safeValue(prev.current),
      next: safeValue(value),
      timestamp: Date.now(),
      route: window.location.pathname,
      platform: getPlatform(),
      pipActive: options?.pipActive ?? false,
      stack: getStack(),
    };

    // fire-and-forget (don't await inside render effect)
    logDebug(payload).catch(() => {});

    prev.current = value;
  }, [name, value]);

function safeValue(value: any) {
  if (value == null) return value;
  if (typeof value === "string" || typeof value === "number" || typeof value === "boolean") {
    return value;
  }
  if (Array.isArray(value)) {
    return value.slice(0, 5); // avoid massive payloads
  }
  if (typeof value === "object") {
    return {
      id: value.id,
      type: value.type,
      name: value.name,
    };
  }
  return String(value);
}

function getStack() {
  const stack = new Error().stack;
  if (!stack) return undefined;
  return stack
    .split("\n")
    .slice(2, 6) // trim noise
    .join("\n");
}

function getPlatform() {
  if (/iPhone|iPad|iPod/.test(navigator.userAgent)) return "ios";
  if ((window as any).Capacitor) return "capacitor";
  return "web";
}


}
