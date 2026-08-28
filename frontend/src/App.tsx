import { useEffect, useState } from "react";
import { fetchAlarms } from "./api";
import type { EnrichedAlarm } from "./types";
import { SeverityFilter } from "./components/SeverityFilter";
import { AlarmList } from "./components/AlarmList";
import { AlarmDetail } from "./components/AlarmDetail";
import "./index.css";

export default function App() {
  const [alarms, setAlarms] = useState<EnrichedAlarm[]>([]);
  const [severity, setSeverity] = useState("all");
  const [selectedId, setSelectedId] = useState<string | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    setLoading(true);
    setError(null);
    fetchAlarms(severity === "all" ? undefined : severity)
      .then((data) => {
        setAlarms(data);
        setSelectedId((current) => {
          if (current && data.some((a) => a.alarm_id === current)) return current;
          return data[0]?.alarm_id ?? null;
        });
      })
      .catch((err) => setError(String(err)))
      .finally(() => setLoading(false));
  }, [severity]);

  const selectedAlarm = alarms.find((a) => a.alarm_id === selectedId) ?? null;

  return (
    <div className="app">
      <header>
        <h1>Alarm to Procedure Lookup</h1>
      </header>

      <SeverityFilter value={severity} onChange={setSeverity} />

      {error && <p className="error">Couldn't reach the API: {error}</p>}
      {loading && <p className="loading">Loading…</p>}

      <div className="layout">
        <AlarmList alarms={alarms} selectedId={selectedId} onSelect={setSelectedId} />
        {selectedAlarm ? (
          <AlarmDetail alarm={selectedAlarm} />
        ) : (
          !loading && <p className="empty">Select an alarm to see its details.</p>
        )}
      </div>
    </div>
  );
}
