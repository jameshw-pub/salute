import type { EnrichedAlarm } from "../types";

interface Props {
  alarms: EnrichedAlarm[];
  selectedId: string | null;
  onSelect: (alarmId: string) => void;
}

export function AlarmList({ alarms, selectedId, onSelect }: Props) {
  if (alarms.length === 0) {
    return <p className="empty">No alarms match this filter.</p>;
  }

  return (
    <ul className="alarm-list">
      {alarms.map((alarm) => (
        <li
          key={alarm.alarm_id}
          className={`alarm-row severity-${alarm.severity}${alarm.alarm_id === selectedId ? " selected" : ""}`}
          onClick={() => onSelect(alarm.alarm_id)}
        >
          <div className="alarm-row-top">
            <span className={`badge badge-${alarm.severity}`}>{alarm.severity}</span>
            <span className="alarm-id">{alarm.alarm_id}</span>
            {alarm.needs_review && <span className="badge badge-review">needs review</span>}
          </div>
          <div className="alarm-message">{alarm.message}</div>
        </li>
      ))}
    </ul>
  );
}
