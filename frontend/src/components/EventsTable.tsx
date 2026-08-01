import type { LogEvent } from "../types";
import { SeverityBadge } from "./SeverityBadge";

export function EventsTable({ events }: { events: LogEvent[] }) {
  if (events.length === 0) {
    return (
      <p className="py-8 text-center text-sm text-mist-500">
        No events to show.
      </p>
    );
  }

  return (
    <div className="overflow-x-auto">
      <table className="w-full text-left text-sm">
        <thead>
          <tr className="border-b border-ink-700 font-mono text-xs uppercase tracking-wide text-mist-500">
            <th className="py-2 pr-4">Time</th>
            <th className="py-2 pr-4">Severity</th>
            <th className="py-2 pr-4">Host</th>
            <th className="py-2 pr-4">User</th>
            <th className="py-2 pr-4">Source IP</th>
            <th className="py-2 pr-4">Process</th>
            <th className="py-2 pr-4">Event</th>
          </tr>
        </thead>
        <tbody>
          {events.map((event) => (
            <tr key={event.id} className="border-b border-ink-800 align-top">
              <td className="whitespace-nowrap py-2 pr-4 font-mono text-xs text-mist-500">
                {event.timestamp ? new Date(event.timestamp).toLocaleString() : "—"}
              </td>
              <td className="py-2 pr-4">
                <SeverityBadge severity={event.severity} />
              </td>
              <td className="py-2 pr-4 text-mist-100">{event.hostname ?? "—"}</td>
              <td className="py-2 pr-4 text-mist-100">{event.username ?? "—"}</td>
              <td className="py-2 pr-4 font-mono text-xs text-mist-300">
                {event.source_ip ?? "—"}
              </td>
              <td className="max-w-xs truncate py-2 pr-4 font-mono text-xs text-mist-300" title={event.command_line ?? undefined}>
                {event.process_name ?? "—"}
              </td>
              <td className="py-2 pr-4">
                {event.event_id ? (
                  <span className="font-mono text-xs text-phosphor">{event.event_id}</span>
                ) : (
                  <span className="text-mist-700">—</span>
                )}
                {event.event_description && (
                  <p className="text-xs text-mist-500">{event.event_description}</p>
                )}
              </td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}
