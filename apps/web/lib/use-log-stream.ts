"use client";

import { useCallback, useEffect, useRef, useState } from "react";

// ── Types ───────────────────────────────────────────────────────────────────

export interface LogEntry {
  id: string;
  run_id: string | null;
  agent_role: string | null;
  level: "info" | "success" | "warning" | "error";
  message: string;
  payload: Record<string, unknown>;
  timestamp: string;
}

export type ConnectionState = "connecting" | "connected" | "disconnected";

const WS_BASE =
  process.env.NEXT_PUBLIC_WS_URL ??
  process.env.NEXT_PUBLIC_API_URL?.replace(/^http/, "ws") ??
  "ws://localhost:8000";

const WS_PATH = `${WS_BASE}/api/v1/ws/logs`;

const MAX_RECONNECT_DELAY = 15_000;
const INITIAL_RECONNECT_DELAY = 500;

// ── Hook ────────────────────────────────────────────────────────────────────

export function useLogStream() {
  const [logs, setLogs] = useState<LogEntry[]>([]);
  const [connectionState, setConnectionState] =
    useState<ConnectionState>("disconnected");
  const wsRef = useRef<WebSocket | null>(null);
  const retryRef = useRef<ReturnType<typeof setTimeout> | null>(null);
  const delayRef = useRef(INITIAL_RECONNECT_DELAY);
  const mountedRef = useRef(true);
  const connectRef = useRef<() => void>(() => {});

  const scheduleReconnect = useCallback(() => {
    if (!mountedRef.current) return;
    const delay = delayRef.current;
    delayRef.current = Math.min(delay * 2, MAX_RECONNECT_DELAY);
    retryRef.current = setTimeout(() => connectRef.current(), delay);
  }, []);

  const connect = useCallback(() => {
    if (wsRef.current?.readyState === WebSocket.OPEN) return;

    setConnectionState("connecting");
    const ws = new WebSocket(WS_PATH);
    wsRef.current = ws;

    ws.onopen = () => {
      if (!mountedRef.current) {
        ws.close();
        return;
      }
      setConnectionState("connected");
      delayRef.current = INITIAL_RECONNECT_DELAY;
    };

    ws.onmessage = (event: MessageEvent) => {
      try {
        const data = JSON.parse(event.data);

        // Ignore heartbeats
        if (data.type === "heartbeat") return;

        const entry = data as LogEntry;
        // Only accept well-formed log entries
        if (entry.id && entry.message && entry.level) {
          setLogs((prev) => [...prev, entry]);
        }
      } catch {
        // Malformed message — skip silently
      }
    };

    ws.onclose = () => {
      if (!mountedRef.current) return;
      setConnectionState("disconnected");
      wsRef.current = null;
      scheduleReconnect();
    };

    ws.onerror = () => {
      // onclose will fire after onerror, so reconnect is handled there
    };
  }, [scheduleReconnect]);

  // Keep connectRef in sync so scheduleReconnect can call the current version.
  useEffect(() => {
    connectRef.current = connect;
  });

  const disconnect = useCallback(() => {
    mountedRef.current = false;
    if (retryRef.current) clearTimeout(retryRef.current);
    wsRef.current?.close();
    wsRef.current = null;
  }, []);

  useEffect(() => {
    mountedRef.current = true;
    connect();

    return () => {
      disconnect();
    };
  }, [connect, disconnect]);

  const clearLogs = useCallback(() => {
    setLogs([]);
  }, []);

  return { logs, connectionState, clearLogs } as const;
}
