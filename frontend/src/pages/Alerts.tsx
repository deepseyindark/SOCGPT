import { useEffect, useState } from "react";
import { CheckCircle2, ShieldAlert } from "lucide-react";
import { Sidebar } from "../components/Sidebar";
import { SeverityBadge } from "../components/SeverityBadge";
import { MitreBadge } from "../components/MitreBadge";
import { EventsTable } from "../components/EventsTable";
import { ThreatIntelPanel } from "../components/ThreatIntelPanel";
import { apiClient } from "../api/client";
import type { Alert, AlertDetail, AlertStatus } from "../types";

const STATUS_FILTERS: { value: AlertStatus | "all"; label: string }[] = [
  { value: "open", label: "Open" },
  { value: "acknowledged", label: "Acknowledged" },
  { value: "resolved", label: "Resolved" },
  { value: "all", label: "All" },
];

export function Alerts() {
  const [statusFilter, setStatusFilter] = useState<AlertStatus | "all">("open");
  const [alerts, setAlerts] = useState<Alert[]>([]);
  const [loading, setLoading] = useState(true);

  const [selectedAlertId, setSelectedAlertId] = useState<string | null>(null);
  const [detail, setDetail] = useState<AlertDetail | null>(null);
  const [detailLoading, setDetailLoading] = useState(false);

  async function fetchAlerts() {
    setLoading(true);
    try {
      const params = statusFilter === "all" ? {} : { status: statusFilter };
      const res = await apiClient.get<Alert[]>("/alerts", { params });
      setAlerts(res.data);
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => {
    fetchAlerts();
    setSelectedAlertId(null);
    setDetail(null);
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [statusFilter]);

  async function openAlert(alertId: string) {
    setSelectedAlertId(alertId);
    setDetailLoading(true);
    try {
      const res = await apiClient.get<AlertDetail>(`/alerts/${alertId}`);
      setDetail(res.data);
    } finally {
      setDetailLoading(false);
    }
  }

  async function updateStatus(alertId: string, status: AlertStatus) {
    await apiClient.patch(`/alerts/${alertId}`, { status });
    await fetchAlerts();
    if (selectedAlertId === alertId) {
      const res = await apiClient.get<AlertDetail>(`/alerts/${alertId}`);
      setDetail(res.data);
    }
  }

  return (
    <div className="flex h-screen bg-ink-950">
      <Sidebar />

      <main className="flex-1 overflow-y-auto px-8 py-8">
        <header className="mb-6 flex items-center justify-between">
          <div>
            <p className="font-mono text-xs uppercase tracking-wide text-mist-500">
              Threat detection
            </p>
            <h1 className="font-display text-2xl font-semibold text-mist-100">
              Alerts
            </h1>
          </div>

          <div className="flex gap-1 rounded-md border border-ink-700 bg-ink-900 p-1">
            {STATUS_FILTERS.map((f) => (
              <button
                key={f.value}
                onClick={() => setStatusFilter(f.value)}
                className={`rounded px-3 py-1.5 text-xs font-medium transition ${
                  statusFilter === f.value
                    ? "bg-ink-700 text-phosphor"
                    : "text-mist-500 hover:text-mist-100"
                }`}
              >
                {f.label}
              </button>
            ))}
          </div>
        </header>

        <section className="grid grid-cols-1 gap-4 lg:grid-cols-2">
          <div className="rounded-lg border border-ink-700 bg-ink-800 p-5">
            <p className="mb-4 font-mono text-xs uppercase tracking-wide text-mist-500">
              {alerts.length} alert{alerts.length === 1 ? "" : "s"}
            </p>

            {loading && <p className="text-sm text-mist-500">Loading…</p>}

            {!loading && alerts.length === 0 && (
              <div className="flex flex-col items-center gap-2 py-10 text-center">
                <ShieldAlert size={28} className="text-mist-700" />
                <p className="text-sm text-mist-500">
                  No {statusFilter === "all" ? "" : statusFilter} alerts right now.
                </p>
              </div>
            )}

            <ul className="flex flex-col gap-1">
              {alerts.map((alert) => (
                <li key={alert.id}>
                  <button
                    onClick={() => openAlert(alert.id)}
                    className={`flex w-full flex-col gap-1 rounded-md px-3 py-2.5 text-left transition hover:bg-ink-700 ${
                      selectedAlertId === alert.id ? "bg-ink-700" : ""
                    }`}
                  >
                    <div className="flex items-center justify-between gap-3">
                      <span className="truncate text-sm text-mist-100">{alert.title}</span>
                      <SeverityBadge severity={alert.severity} />
                    </div>
                    <div className="flex items-center gap-2">
                      <span className="font-mono text-xs text-mist-500">
                        {[alert.hostname, alert.username].filter(Boolean).join(" · ") || "—"}
                      </span>
                      {alert.mitre_technique_id && (
                        <MitreBadge
                          techniqueId={alert.mitre_technique_id}
                          techniqueName={alert.mitre_technique_name}
                          url={alert.mitre_url}
                        />
                      )}
                    </div>
                  </button>
                </li>
              ))}
            </ul>
          </div>

          <div className="rounded-lg border border-ink-700 bg-ink-800 p-5">
            {!selectedAlertId && (
              <p className="text-sm text-mist-500">
                Select an alert on the left to see details and matched events.
              </p>
            )}

            {selectedAlertId && detailLoading && (
              <p className="text-sm text-mist-500">Loading…</p>
            )}

            {selectedAlertId && !detailLoading && detail && (
              <div className="flex flex-col gap-4">
                <div>
                  <div className="mb-1 flex items-center gap-2">
                    <SeverityBadge severity={detail.severity} />
                    <span className="font-mono text-xs text-mist-500">{detail.rule_name}</span>
                  </div>
                  <h2 className="font-display text-lg font-semibold text-mist-100">
                    {detail.title}
                  </h2>
                  <p className="mt-1 text-sm text-mist-300">{detail.description}</p>

                  {detail.mitre_technique_id && (
                    <div className="mt-3 flex items-center gap-2 rounded-md border border-ink-700 bg-ink-900 px-3 py-2">
                      <MitreBadge
                        techniqueId={detail.mitre_technique_id}
                        techniqueName={detail.mitre_technique_name}
                        url={detail.mitre_url}
                      />
                      <span className="text-xs text-mist-300">{detail.mitre_technique_name}</span>
                      <span className="ml-auto font-mono text-[11px] uppercase tracking-wide text-mist-500">
                        {detail.mitre_tactic}
                      </span>
                    </div>
                  )}
                </div>

                <div className="flex gap-2">
                  {detail.status !== "acknowledged" && (
                    <button
                      onClick={() => updateStatus(detail.id, "acknowledged")}
                      className="rounded-md border border-ink-600 px-3 py-1.5 text-xs text-mist-100 transition hover:bg-ink-700"
                    >
                      Acknowledge
                    </button>
                  )}
                  {detail.status !== "resolved" && (
                    <button
                      onClick={() => updateStatus(detail.id, "resolved")}
                      className="flex items-center gap-1.5 rounded-md border border-signal-info/40 px-3 py-1.5 text-xs text-signal-info transition hover:bg-signal-info/10"
                    >
                      <CheckCircle2 size={13} />
                      Resolve
                    </button>
                  )}
                  {detail.status !== "open" && (
                    <button
                      onClick={() => updateStatus(detail.id, "open")}
                      className="rounded-md border border-ink-600 px-3 py-1.5 text-xs text-mist-500 transition hover:bg-ink-700"
                    >
                      Reopen
                    </button>
                  )}
                </div>

                {detail.source_ip && <ThreatIntelPanel ip={detail.source_ip} />}

                <div>
                  <p className="mb-2 font-mono text-xs uppercase tracking-wide text-mist-500">
                    Matched events ({detail.matched_events.length})
                  </p>
                  <EventsTable events={detail.matched_events} />
                </div>
              </div>
            )}
          </div>
        </section>
      </main>
    </div>
  );
}
