import { useCallback, useEffect, useRef, useState } from "react";
import { wsUrl } from "@/services/api";

export interface WsMessage {
  type: string;
  scan_id?: string;
  progress?: number;
  message?: string;
  score?: number;
  score_after_fix?: number;
  vulnerability?: { title: string; severity: string; file_path: string };
}

export function useScanWebSocket(scanId: string | null) {
  const [progress, setProgress] = useState(0);
  const [status, setStatus] = useState("");
  const [liveVulns, setLiveVulns] = useState<WsMessage["vulnerability"][]>([]);
  const [complete, setComplete] = useState(false);
  const [failed, setFailed] = useState(false);
  const wsRef = useRef<WebSocket | null>(null);

  const connect = useCallback(() => {
    if (!scanId) return;
    const ws = new WebSocket(wsUrl(scanId));
    wsRef.current = ws;
    ws.onmessage = (ev) => {
      const data: WsMessage = JSON.parse(ev.data);
      if (data.progress != null) setProgress(data.progress);
      if (data.message) setStatus(data.message);
      if (data.type === "vulnerability" && data.vulnerability) {
        setLiveVulns((prev) => [...prev, data.vulnerability!]);
      }
      if (data.type === "complete") setComplete(true);
      if (data.type === "error") {
        setFailed(true);
        setStatus(data.message || "Scan failed");
      }
    };
    ws.onclose = () => {
      wsRef.current = null;
    };
    return () => ws.close();
  }, [scanId]);

  useEffect(() => {
    const cleanup = connect();
    return () => {
      cleanup?.();
      wsRef.current?.close();
    };
  }, [connect]);

  return { progress, status, liveVulns, complete, failed };
}
