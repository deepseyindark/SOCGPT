import { CheckCircle2, Clock, Loader2, XCircle } from "lucide-react";
import type { UploadStatus } from "../types";

const config: Record<
  UploadStatus,
  { label: string; className: string; Icon: typeof Clock }
> = {
  pending: { label: "Queued", className: "text-mist-500", Icon: Clock },
  processing: { label: "Processing", className: "text-signal-medium", Icon: Loader2 },
  completed: { label: "Completed", className: "text-signal-info", Icon: CheckCircle2 },
  failed: { label: "Failed", className: "text-signal-critical", Icon: XCircle },
};

export function UploadStatusBadge({ status }: { status: UploadStatus }) {
  const { label, className, Icon } = config[status];
  const spinning = status === "processing";

  return (
    <span className={`inline-flex items-center gap-1.5 font-mono text-xs ${className}`}>
      <Icon size={13} className={spinning ? "animate-spin" : ""} />
      {label}
    </span>
  );
}
