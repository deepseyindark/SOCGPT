interface StatCardProps {
  label: string;
  value: number;
  accent?: "critical" | "high" | "medium" | "low" | "info" | "default";
}

const accentClasses: Record<NonNullable<StatCardProps["accent"]>, string> = {
  critical: "text-signal-critical",
  high: "text-signal-high",
  medium: "text-signal-medium",
  low: "text-signal-low",
  info: "text-signal-info",
  default: "text-mist-100",
};

export function StatCard({ label, value, accent = "default" }: StatCardProps) {
  return (
    <div className="rounded-lg border border-ink-700 bg-ink-800 px-5 py-4">
      <p className="font-mono text-xs uppercase tracking-wide text-mist-500">
        {label}
      </p>
      <p className={`mt-2 font-display text-3xl font-semibold ${accentClasses[accent]}`}>
        {value}
      </p>
    </div>
  );
}
