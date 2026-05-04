export interface StatBarProps {
  label: string;
  value: number;
  accent: string;
  suffix?: string;
}

export function StatBar({ label, value, accent, suffix = "%" }: StatBarProps) {
  const pct = Math.max(0, Math.min(100, value));

  return (
    <div className="stat-bar">
      <div className="stat-bar__header">
        <span className="stat-bar__label">{label}</span>
        <span className="stat-bar__value">
          {pct}
          {suffix}
        </span>
      </div>
      <div className="stat-bar__track" aria-hidden="true">
        <div className="stat-bar__fill" style={{ width: `${pct}%`, background: accent }} />
      </div>
    </div>
  );
}
