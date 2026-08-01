import { ExternalLink } from "lucide-react";

interface MitreBadgeProps {
  techniqueId: string;
  techniqueName?: string | null;
  url?: string | null;
}

export function MitreBadge({ techniqueId, techniqueName, url }: MitreBadgeProps) {
  if (!url) {
    return (
      <span className="inline-flex items-center gap-1 rounded-full border border-ink-600 bg-ink-900 px-2 py-0.5 font-mono text-[11px] text-mist-300">
        {techniqueId}
      </span>
    );
  }

  return (
    <a
      href={url}
      target="_blank"
      rel="noopener noreferrer"
      title={techniqueName ?? undefined}
      onClick={(e) => e.stopPropagation()}
      className="group inline-flex"
    >
      <span className="inline-flex items-center gap-1 rounded-full border border-ink-600 bg-ink-900 px-2 py-0.5 font-mono text-[11px] text-mist-300 transition group-hover:border-phosphor/50 group-hover:text-phosphor">
        {techniqueId}
        <ExternalLink size={10} className="text-mist-500 transition group-hover:text-phosphor" />
      </span>
    </a>
  );
}
