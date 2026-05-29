"use client";

import { useQuery } from "@tanstack/react-query";
import { useEffect, useRef, useState } from "react";
import { notificationsApi } from "../api";
import { useAuth } from "./useAuth";
import type { Notification } from "../types";

export function useNotifications() {
  const { isAuthenticated, token } = useAuth();
  const wsRef = useRef<WebSocket | null>(null);
  const reconnectTimerRef = useRef<ReturnType<typeof setTimeout> | null>(null);
  const [realtime, setRealtime] = useState<Notification[]>([]);

  const historyQuery = useQuery({
    queryKey: ["notifications"],
    queryFn: notificationsApi.list,
    enabled: isAuthenticated,
  });

  useEffect(() => {
    if (!isAuthenticated || !token) return;

    function connectWs() {
      const wsUrl = (process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000")
        .replace("http", "ws");
      const ws = new WebSocket(`${wsUrl}/ws/notifications?token=${token}`);

      ws.onmessage = (event) => {
        try {
          const notification = JSON.parse(event.data);
          setRealtime((prev) => [notification, ...prev]);
        } catch {
          /* ignore non-JSON messages */
        }
      };

      ws.onclose = () => {
        reconnectTimerRef.current = setTimeout(connectWs, 5000);
      };

      wsRef.current = ws;
    }

    connectWs();
    return () => {
      if (reconnectTimerRef.current) {
        clearTimeout(reconnectTimerRef.current);
      }
      wsRef.current?.close();
    };
  }, [isAuthenticated, token]);

  const all = [...realtime, ...(historyQuery.data ?? [])];
  const unreadCount = all.filter((n) => !n.is_read).length;

  return {
    notifications: all,
    unreadCount,
    isLoading: historyQuery.isLoading,
    refetch: historyQuery.refetch,
  };
}
