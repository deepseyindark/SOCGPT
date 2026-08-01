import { useEffect, useState } from "react";
import { Sidebar } from "../components/Sidebar";
import { MitreBadge } from "../components/MitreBadge";
import { apiClient } from "../api/client";
import type { MitreTechnique } from "../types";

export function MitreCoverage() {
  const [techniques, setTechniques] = useState<MitreTechnique[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    apiClient.get<MitreTechnique[]>("/mitre/techniques").then((res) => {
      setTechniques(res.data);
      setLoading(false);
    });
  }, []);

  const byTactic = techniques.reduce<Record<string, MitreTechnique[]>>((acc, t) => {
    (acc[t.tactic] ??= []).push(t);
    return acc;
  }, {});

  const tactics = Object.keys(byTactic).sort();

  return (
    <div className="flex h-screen bg-ink-950">
      <Sidebar />

      <main className="flex-1 overflow-y-auto px-8 py-8">
        <header className="mb-2">
          <p className="font-mono text-xs uppercase tracking-wide text-mist-500">
            Threat detection
          </p>
          <h1 className="font-display text-2xl font-semibold text-mist-100">
            ATT&CK coverage
          </h1>
        </header>
        <p className="mb-8 max-w-2xl text-sm text-mist-500">
          Every MITRE ATT&CK technique the current rule set can detect,
          organized by tactic, with how many alerts each has actually
          raised. A technique showing zero is covered but hasn't fired —
          not a gap in detection logic.
        </p>

        {loading && <p className="text-sm text-mist-500">Loading…</p>}

        <div className="grid grid-cols-1 gap-4 md:grid-cols-2 xl:grid-cols-4">
          {tactics.map((tactic) => (
            <div key={tactic} className="rounded-lg border border-ink-700 bg-ink-800 p-4">
              <p className="mb-3 font-mono text-xs uppercase tracking-wide text-phosphor-dim">
                {tactic}
              </p>
              <div className="flex flex-col gap-2">
                {byTactic[tactic].map((t) => (
                  <div
                    key={t.rule_name}
                    className="flex flex-col gap-1.5 rounded-md border border-ink-700 bg-ink-900 p-3"
                  >
                    <div className="flex items-center justify-between gap-2">
                      <MitreBadge techniqueId={t.technique_id} techniqueName={t.technique_name} url={t.url} />
                      <span
                        className={`rounded-full px-2 py-0.5 font-mono text-[11px] ${
                          t.alert_count > 0
                            ? "bg-phosphor/15 text-phosphor"
                            : "bg-ink-700 text-mist-700"
                        }`}
                      >
                        {t.alert_count}
                      </span>
                    </div>
                    <p className="text-xs text-mist-300">{t.technique_name}</p>
                  </div>
                ))}
              </div>
            </div>
          ))}
        </div>
      </main>
    </div>
  );
}
