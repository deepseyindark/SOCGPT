import { useState } from "react";
import { AlertTriangle, Radar, RefreshCw, Zap } from "lucide-react";
import { apiClient } from "../api/client";
import type { ProviderResult, ThreatIntelResponse } from "../types";

const PROVIDER_LABELS: Record<string, string> = {
  virustotal: "VirusTotal",
  abuseipdb: "AbuseIPDB",
  shodan: "Shodan",
  otx: "AlienVault OTX",
};

function ProviderCard({ result }: { result: ProviderResult }) {
  const label = PROVIDER_LABELS[result.provider] ?? result.provider;

  if (!result.configured) {
    return (
      <div className="rounded-md border border-ink-700 bg-ink-900 p-3 opacity-60">
        <p className="text-sm font-medium text-mist-300">{label}</p>
        <p className="mt-1 text-xs text-mist-700">Not configured — add an API key to enable this source.</p>
      </div>
    );
  }

  if (result.error) {
    return (
      <div className="rounded-md border border-signal-critical/30 bg-ink-900 p-3">
        <p className="text-sm font-medium text-mist-300">{label}</p>
        <p className="mt-1 text-xs text-signal-critical">{result.error}</p>
      </div>
    );
  }

  return (
    <div className="rounded-md border border-ink-700 bg-ink-900 p-3">
      <div className="flex items-center justify-between gap-2">
        <p className="text-sm font-medium text-mist-100">{label}</p>
        {result.malicious_score !== null && (
          <span
            className={`rounded-full px-2 py-0.5 font-mono text-[11px] ${
              result.malicious_score >= 75
                ? "bg-signal-critical/15 text-signal-critical"
                : result.malicious_score >= 25
                ? "bg-signal-medium/15 text-signal-medium"
                : "bg-signal-info/15 text-signal-info"
            }`}
          >
            {result.malicious_score}
          </span>
        )}
      </div>

      {result.summary && <p className="mt-1 text-xs text-mist-300">{result.summary}</p>}

      <p className="mt-1.5 font-mono text-[11px] text-mist-500">
        {[result.org, result.country, result.asn ? `ASN ${result.asn}` : null]
          .filter(Boolean)
          .join(" · ") || "—"}
      </p>

      {result.tags.length > 0 && (
        <div className="mt-2 flex flex-wrap gap-1">
          {result.tags.slice(0, 6).map((tag) => (
            <span
              key={tag}
              className="rounded-full bg-ink-800 px-2 py-0.5 font-mono text-[10px] text-mist-500"
            >
              {tag}
            </span>
          ))}
        </div>
      )}
    </div>
  );
}

export function ThreatIntelPanel({ ip }: { ip: string }) {
  const [result, setResult] = useState<ThreatIntelResponse | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  async function runLookup() {
    setLoading(true);
    setError(null);
    try {
      const res = await apiClient.get<ThreatIntelResponse>(
        `/threat-intel/ip/${encodeURIComponent(ip)}`
      );
      setResult(res.data);
    } catch (err: any) {
      setError(err.response?.data?.detail ?? "Lookup failed.");
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="rounded-md border border-ink-700 bg-ink-800 p-3">
      <div className="mb-2 flex items-center justify-between">
        <p className="flex items-center gap-1.5 font-mono text-xs uppercase tracking-wide text-mist-500">
          <Radar size={13} />
          Threat intel — {ip}
        </p>
        {result && (
          <span className="font-mono text-[10px] text-mist-700">
            {result.cached ? "cached" : "live lookup"}
          </span>
        )}
      </div>

      {!result && (
        <button
          onClick={runLookup}
          disabled={loading}
          className="flex items-center gap-2 rounded-md border border-phosphor/40 px-3 py-1.5 text-xs text-phosphor transition hover:bg-phosphor/10 disabled:opacity-50"
        >
          <Zap size={13} />
          {loading ? "Checking VirusTotal, AbuseIPDB, Shodan, OTX…" : `Look up ${ip}`}
        </button>
      )}

      {error && (
        <p className="flex items-center gap-1.5 text-xs text-signal-critical">
          <AlertTriangle size={13} />
          {error}
        </p>
      )}

      {result && (
        <div className="flex flex-col gap-2">
          <div className="grid grid-cols-1 gap-2 sm:grid-cols-2">
            {result.providers.map((p) => (
              <ProviderCard key={p.provider} result={p} />
            ))}
          </div>
          <button
            onClick={runLookup}
            disabled={loading}
            className="mt-1 flex w-fit items-center gap-1.5 text-xs text-mist-500 transition hover:text-phosphor"
          >
            <RefreshCw size={12} className={loading ? "animate-spin" : ""} />
            Refresh
          </button>
        </div>
      )}
    </div>
  );
}
