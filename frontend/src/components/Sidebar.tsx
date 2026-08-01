import { NavLink } from "react-router-dom";
import {
  LayoutDashboard,
  ShieldAlert,
  FileSearch,
  Radar,
  FileText,
  Crosshair,
  LogOut,
  Terminal,
} from "lucide-react";
import { useAuth } from "../context/AuthContext";

const links = [
  { to: "/dashboard", label: "Dashboard", icon: LayoutDashboard },
  { to: "/logs", label: "Logs", icon: FileText },
  { to: "/alerts", label: "Alerts", icon: ShieldAlert },
  { to: "/mitre", label: "ATT&CK Coverage", icon: Crosshair },
];

const upcoming = [
  { label: "Threat Intel", icon: Radar, phase: "Phase 5" },
  { label: "Investigations", icon: FileSearch, phase: "Phase 9" },
];

export function Sidebar() {
  const { user, logout } = useAuth();

  return (
    <aside className="flex h-screen w-64 flex-col justify-between border-r border-ink-700 bg-ink-900">
      <div>
        <div className="flex items-center gap-2 border-b border-ink-700 px-5 py-5">
          <Terminal size={20} className="text-phosphor" />
          <span className="font-display text-lg font-semibold tracking-tight text-mist-100">
            SOCGPT
          </span>
        </div>

        <nav className="mt-4 flex flex-col gap-1 px-3">
          {links.map(({ to, label, icon: Icon }) => (
            <NavLink
              key={to}
              to={to}
              className={({ isActive }) =>
                `flex items-center gap-3 rounded-md px-3 py-2 text-sm font-medium transition ${
                  isActive
                    ? "bg-ink-800 text-phosphor"
                    : "text-mist-300 hover:bg-ink-800 hover:text-mist-100"
                }`
              }
            >
              <Icon size={16} />
              {label}
            </NavLink>
          ))}

          {upcoming.map(({ label, icon: Icon, phase }) => (
            <div
              key={label}
              className="flex cursor-not-allowed items-center justify-between rounded-md px-3 py-2 text-sm text-mist-700"
              title={`Ships in ${phase}`}
            >
              <span className="flex items-center gap-3">
                <Icon size={16} />
                {label}
              </span>
              <span className="font-mono text-[10px] text-mist-700">{phase}</span>
            </div>
          ))}
        </nav>
      </div>

      <div className="border-t border-ink-700 px-5 py-4">
        <p className="truncate text-sm font-medium text-mist-100">
          {user?.full_name}
        </p>
        <p className="truncate font-mono text-xs uppercase tracking-wide text-phosphor-dim">
          {user?.role}
        </p>
        <button
          onClick={logout}
          className="mt-3 flex items-center gap-2 text-sm text-mist-500 transition hover:text-signal-critical"
        >
          <LogOut size={14} />
          Sign out
        </button>
      </div>
    </aside>
  );
}
