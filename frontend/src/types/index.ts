export type Severity = "LOW" | "MEDIUM" | "HIGH";
export type AlertStatus = "OPEN" | "REVIEWED" | "DISMISSED";

export interface Alert {
  id: number;
  source_ip: string | null;
  severity: Severity;
  risk_score: number;
  title: string;
  description: string;
  first_seen: string;
  last_seen: string;
  event_count: number;
  status: AlertStatus;
  created_at: string;
  rule_code: string;
  rule_name: string;
}

export interface LogEvent {
  id: number;
  timestamp: string;
  ip_address: string;
  event_type: string;
  username: string | null;
  endpoint: string;
  http_method: string;
  http_status: number;
  user_agent: string | null;
}

export interface ImportResult {
  id: number;
  filename: string;
  file_type: string;
  total_rows: number;
  valid_rows: number;
  invalid_rows: number;
  imported_at: string;
  alerts_created: number;
}

export interface DashboardSummary {
  total_events: number;
  failed_logins: number;
  unauthorized_access_attempts: number;
  suspicious_ips: number;
  low_alerts: number;
  medium_alerts: number;
  high_alerts: number;
  recent_alerts: Alert[];
  top_source_ips: { source_ip: string; alert_count: number }[];
  events_last_24_hours: { hour: string; event_count: number }[];
}

export interface DetectionRule {
  id: number;
  code: string;
  name: string;
  description: string;
  severity: Severity;
  threshold: number;
  time_window_minutes: number;
  enabled: boolean;
}
