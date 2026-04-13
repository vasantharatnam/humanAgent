"use client";

import { useEffect, useEffectEvent, useRef } from "react";
import type { WSEvent } from "@/lib/types";

const WS_URL = process.env.NEXT_PUBLIC_WS_URL || "ws://localhost:8000/ws/supervisor";

export function useWebSocket(onEvent: (event: WSEvent) => void) {
  const wsRef = useRef<WebSocket | null>(null);
  const handleEvent = useEffectEvent((event: WSEvent) => {
    onEvent(event);
  });

  useEffect(() => {
    let reconnectTimer: ReturnType<typeof setTimeout> | null = null;
    let disposed = false;

    const connect = () => {
      if (disposed || wsRef.current?.readyState === WebSocket.OPEN) return;

      const ws = new WebSocket(WS_URL);

      ws.onopen = () => {
        console.log("[ws] Connected to supervisor channel");
      };

      ws.onmessage = (event) => {
        try {
          const parsed: WSEvent = JSON.parse(event.data);
          handleEvent(parsed);
        } catch (e) {
          console.error("[ws] Failed to parse event:", e);
        }
      };

      ws.onclose = () => {
        if (disposed) return;
        console.log("[ws] Disconnected. Reconnecting in 3s...");
        reconnectTimer = setTimeout(() => {
          connect();
        }, 3000);
      };

      ws.onerror = (err) => {
        console.error("[ws] Error:", err);
        ws.close();
      };

      wsRef.current = ws;
    };

    connect();

    return () => {
      disposed = true;
      if (reconnectTimer) clearTimeout(reconnectTimer);
      wsRef.current?.close();
    };
  }, []);
}
