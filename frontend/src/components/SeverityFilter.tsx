const SEVERITIES = ["all", "critical", "warning", "info"] as const;

interface Props {
  value: string;
  onChange: (severity: string) => void;
}

export function SeverityFilter({ value, onChange }: Props) {
  return (
    <div className="severity-filter">
      {SEVERITIES.map((s) => (
        <button
          key={s}
          className={`severity-btn severity-${s}${value === s ? " active" : ""}`}
          onClick={() => onChange(s)}
        >
          {s}
        </button>
      ))}
    </div>
  );
}
