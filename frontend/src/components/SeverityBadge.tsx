import type { Severity } from "../types";

const config: Record<Severity, { label: string; className: string }> = {
  critical: { label: "Critical", className: "bg-signal-critical/15 text-signal-critical border-signal-critical/30" },
  high: { label: "High", className: "bg-signal-high/15 text-signal-high border-signal-high/30" },
  medium: { label: "Medium", className: "bg-signal-medium/15 text-signal-medium border-signal-medium/30" },
  low: { label: "Low", className: "bg-signal-low/15 text-signal-low border-signal-low/30" },
  info: { label: "Info", className: "bg-signal-info/15 text-signal-info border-signal-info/30" },
};

export function SeverityBadge({ severity }: { severity: Severity }) {
  const { label, className } = config[severity];
  return (
    <span
      className={`inline-flex items-center rounded-full border px-2 py-0.5 font-mono text-[11px] uppercase tracking-wide ${className}`}
    >
      {label}
    </span>
  );
}
