import type { EnrichedAlarm } from "./types";

const API_BASE = import.meta.env.VITE_API_BASE ?? "http://localhost:8000";

export async function fetchAlarms(severity?: string): Promise<EnrichedAlarm[]> {
  const url = new URL("/api/alarms", API_BASE);
  if (severity) url.searchParams.set("severity", severity);
  const res = await fetch(url);
  if (!res.ok) throw new Error(`Failed to fetch alarms: ${res.status}`);
  return res.json();
}
