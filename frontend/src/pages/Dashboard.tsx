import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { ShieldAlert, UploadCloud } from "lucide-react";
import {
  PieChart,
  Pie,
  Cell,
  ResponsiveContainer,
  Tooltip,
  AreaChart,
  Area,
  XAxis,
  YAxis,
  CartesianGrid,
} from "recharts";
import { apiClient } from "../api/client";
import { useAuth } from "../context/AuthContext";
import { Sidebar } from "../components/Sidebar";
import { StatCard } from "../components/StatCard";
import { SeverityBadge } from "../components/SeverityBadge";
import type { Alert, DashboardSummary } from "../types";

// Placeholder trend — a real day-by-day event/alert volume series is a
// natural Phase 4+ addition once there's enough ingested history to chart.
const placeholderTrend = [
  { day: "Mon", alerts: 0 },
  { day: "Tue", alerts: 0 },
  { day: "Wed", alerts: 0 },
  { day: "Thu", alerts: 0 },
  { day: "Fri", alerts: 0 },
  { day: "Sat", alerts: 0 },
  { day: "Sun", alerts: 0 },
];

export function Dashboard() {
  const { user } = useAuth();
  const [summary, setSummary] = useState<DashboardSummary | null>(null);
  const [recentAlerts, setRecentAlerts] = useState<Alert[]>([]);

  useEffect(() => {
    apiClient.get<DashboardSummary>("/dashboard/summary").then((res) => {
      setSummary(res.data);
    });
    apiClient
      .get<Alert[]>("/alerts", { params: { status: "open", limit: 5 } })
      .then((res) => setRecentAlerts(res.data));
  }, []);

  const severityData = summary
    ? [
        { name: "Critical", value: summary.critical_alerts, color: "#E5484D" },
        { name: "High", value: summary.high_alerts, color: "#F0883E" },
        { name: "Medium", value: summary.medium_alerts, color: "#E8A33D" },
        { name: "Low", value: summary.low_alerts, color: "#4C8DFF" },
      ]
    : [];

  const hasOpenAlerts = summary
    ? summary.critical_alerts + summary.high_alerts + summary.medium_alerts + summary.low_alerts > 0
    : false;

  return (
    <div className="flex h-screen bg-ink-950">
      <Sidebar />

      <main className="flex-1 overflow-y-auto px-8 py-8">
        <header className="mb-8">
          <p className="font-mono text-xs uppercase tracking-wide text-mist-500">
            Overview
          </p>
          <h1 className="font-display text-2xl font-semibold text-mist-100">
            Welcome back, {user?.full_name?.split(" ")[0]}
          </h1>
        </header>

        <section className="mb-8 grid grid-cols-2 gap-4 lg:grid-cols-6">
          <StatCard label="Log events" value={summary?.total_events_ingested ?? 0} accent="info" />
          <StatCard label="Total alerts" value={summary?.total_alerts ?? 0} />
          <StatCard label="Critical" value={summary?.critical_alerts ?? 0} accent="critical" />
          <StatCard label="High" value={summary?.high_alerts ?? 0} accent="high" />
          <StatCard label="Medium" value={summary?.medium_alerts ?? 0} accent="medium" />
          <StatCard label="Low" value={summary?.low_alerts ?? 0} accent="low" />
        </section>

        <section className="grid grid-cols-1 gap-4 lg:grid-cols-3">
          <div className="col-span-2 rounded-lg border border-ink-700 bg-ink-800 p-5">
            <p className="mb-4 font-mono text-xs uppercase tracking-wide text-mist-500">
              Alert volume — last 7 days
            </p>
            <ResponsiveContainer width="100%" height={220}>
              <AreaChart data={placeholderTrend}>
                <defs>
                  <linearGradient id="phosphorFill" x1="0" y1="0" x2="0" y2="1">
                    <stop offset="0%" stopColor="#E8A33D" stopOpacity={0.4} />
                    <stop offset="100%" stopColor="#E8A33D" stopOpacity={0} />
                  </linearGradient>
                </defs>
                <CartesianGrid stroke="#191D26" vertical={false} />
                <XAxis dataKey="day" stroke="#4B515C" fontSize={12} />
                <YAxis stroke="#4B515C" fontSize={12} allowDecimals={false} />
                <Tooltip
                  contentStyle={{
                    background: "#12151C",
                    border: "1px solid #232830",
                    borderRadius: 8,
                    fontSize: 12,
                  }}
                />
                <Area
                  type="monotone"
                  dataKey="alerts"
                  stroke="#E8A33D"
                  fill="url(#phosphorFill)"
                  strokeWidth={2}
                />
              </AreaChart>
            </ResponsiveContainer>
          </div>

          <div className="rounded-lg border border-ink-700 bg-ink-800 p-5">
            <p className="mb-4 font-mono text-xs uppercase tracking-wide text-mist-500">
              Severity distribution
            </p>
            {hasOpenAlerts ? (
              <ResponsiveContainer width="100%" height={220}>
                <PieChart>
                  <Pie
                    data={severityData}
                    dataKey="value"
                    nameKey="name"
                    innerRadius={55}
                    outerRadius={80}
                  >
                    {severityData.map((entry) => (
                      <Cell key={entry.name} fill={entry.color} />
                    ))}
                  </Pie>
                  <Tooltip />
                </PieChart>
              </ResponsiveContainer>
            ) : (
              <div className="flex h-[220px] flex-col items-center justify-center gap-2 text-center">
                <UploadCloud size={28} className="text-mist-700" />
                <p className="max-w-[220px] text-sm text-mist-500">
                  {summary && summary.total_events_ingested > 0
                    ? "Events are flowing in and no open alerts right now — clean board."
                    : "No alerts yet — upload a log to start ingesting events."}
                </p>
              </div>
            )}
          </div>
        </section>

        <section className="mt-4 rounded-lg border border-ink-700 bg-ink-800 p-5">
          <div className="mb-4 flex items-center justify-between">
            <p className="font-mono text-xs uppercase tracking-wide text-mist-500">
              Recent open alerts
            </p>
            <Link to="/alerts" className="text-xs text-phosphor hover:underline">
              View all
            </Link>
          </div>

          {recentAlerts.length === 0 ? (
            <div className="flex flex-col items-center gap-2 py-8 text-center">
              <ShieldAlert size={24} className="text-mist-700" />
              <p className="text-sm text-mist-500">
                Nothing open right now. Upload a log to start detecting.
              </p>
              <Link
                to="/logs"
                className="mt-2 inline-flex items-center gap-2 rounded-md border border-phosphor/40 px-4 py-2 text-sm text-phosphor transition hover:bg-phosphor/10"
              >
                <UploadCloud size={16} />
                Upload logs
              </Link>
            </div>
          ) : (
            <ul className="flex flex-col gap-1">
              {recentAlerts.map((alert) => (
                <li key={alert.id}>
                  <Link
                    to="/alerts"
                    className="flex items-center justify-between gap-3 rounded-md px-3 py-2 text-sm transition hover:bg-ink-700"
                  >
                    <span className="min-w-0 flex-1 truncate text-mist-100">{alert.title}</span>
                    <span className="shrink-0 font-mono text-xs text-mist-500">
                      {[alert.hostname, alert.username].filter(Boolean).join(" · ")}
                    </span>
                    <SeverityBadge severity={alert.severity} />
                  </Link>
                </li>
              ))}
            </ul>
          )}
        </section>
      </main>
    </div>
  );
}
