export type UserRole = "admin" | "manager" | "analyst";

export interface User {
  id: string;
  full_name: string;
  email: string;
  role: UserRole;
  is_active: boolean;
  created_at: string;
}

export interface DashboardSummary {
  total_alerts: number;
  critical_alerts: number;
  high_alerts: number;
  medium_alerts: number;
  low_alerts: number;
  total_investigations: number;
  logs_ingested_today: number;
  total_events_ingested: number;
}

export type LogType =
  | "windows_evtx"
  | "sysmon"
  | "csv"
  | "json"
  | "txt"
  | "cloudtrail"
  | "azure";

export type UploadStatus = "pending" | "processing" | "completed" | "failed";

export type Severity = "critical" | "high" | "medium" | "low" | "info";

export interface LogUpload {
  id: string;
  filename: string;
  log_type: LogType;
  status: UploadStatus;
  uploaded_at: string;
  processed_at: string | null;
  error_message: string | null;
  event_count: number;
}

export interface LogEvent {
  id: string;
  timestamp: string | null;
  hostname: string | null;
  username: string | null;
  source_ip: string | null;
  process_name: string | null;
  command_line: string | null;
  event_id: string | null;
  event_description: string | null;
  severity: Severity;
  raw: string;
}

export interface LogEventPage {
  items: LogEvent[];
  total: number;
  limit: number;
  offset: number;
}

export type AlertStatus = "open" | "acknowledged" | "resolved";

export interface Alert {
  id: string;
  rule_name: string;
  title: string;
  description: string;
  severity: Severity;
  status: AlertStatus;
  hostname: string | null;
  username: string | null;
  source_ip: string | null;
  upload_id: string | null;
  mitre_technique_id: string | null;
  mitre_technique_name: string | null;
  mitre_tactic: string | null;
  mitre_url: string | null;
  created_at: string;
  updated_at: string;
}

export interface AlertDetail extends Alert {
  matched_events: LogEvent[];
}

export interface MitreTechnique {
  rule_name: string;
  technique_id: string;
  technique_name: string;
  tactic: string;
  url: string;
  alert_count: number;
}

export interface ProviderResult {
  provider: string;
  configured: boolean;
  summary: string | null;
  malicious_score: number | null;
  country: string | null;
  asn: string | null;
  org: string | null;
  tags: string[];
  error: string | null;
}

export interface ThreatIntelResponse {
  ip: string;
  cached: boolean;
  providers: ProviderResult[];
}
