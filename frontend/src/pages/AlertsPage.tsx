import { useCallback, useEffect, useState } from "react";
import { Link } from "react-router-dom";

import { EmptyState, ErrorState, LoadingState } from "../components/PageState";
import { SeverityBadge } from "../components/SeverityBadge";
import { api } from "../services/api";
import type { Alert } from "../types";
import { formatDate } from "../utils/format";
import { PageHeading } from "./DashboardPage";

export function AlertsPage() {
  const [alerts, setAlerts] = useState<Alert[] | null>(null);
  const [filters, setFilters] = useState({ severity: "", status: "", source: "" });
  const [error, setError] = useState("");
  const load = useCallback(() => {
    const params = new URLSearchParams();
    if (filters.severity) params.set("severity", filters.severity);
    if (filters.status) params.set("status", filters.status);
    if (filters.source) params.set("source_ip", filters.source);
    api<Alert[]>(`/alerts?${params}`).then(setAlerts).catch((reason: Error) => setError(reason.message));
  }, [filters]);
  useEffect(load, [load]);

  return (
    <div className="space-y-6">
      <PageHeading title="Security alerts" description="Rule-based findings that require human review and may include false positives." />
      <div className="card grid gap-3 p-4 sm:grid-cols-4">
        <select className="field" value={filters.severity} onChange={(event) => setFilters({ ...filters, severity: event.target.value })}><option value="">All severities</option><option>LOW</option><option>MEDIUM</option><option>HIGH</option></select>
        <select className="field" value={filters.status} onChange={(event) => setFilters({ ...filters, status: event.target.value })}><option value="">All statuses</option><option>OPEN</option><option>REVIEWED</option><option>DISMISSED</option></select>
        <input className="field" placeholder="Source IP" value={filters.source} onChange={(event) => setFilters({ ...filters, source: event.target.value })} />
        <button type="button" className="btn-secondary" onClick={() => setFilters({ severity: "", status: "", source: "" })}>Clear filters</button>
      </div>
      {error ? <ErrorState message={error} /> : !alerts ? <LoadingState /> : alerts.length === 0 ? <EmptyState message="No alerts match these filters." /> : (
        <div className="card overflow-x-auto">
          <table className="w-full min-w-[900px]">
            <thead className="border-b border-slate-200 bg-slate-50 text-xs uppercase tracking-wide text-slate-500"><tr>{["Alert", "Source IP", "Severity", "Risk", "Events", "Last seen", "Status"].map((label) => <th className="table-cell" key={label}>{label}</th>)}</tr></thead>
            <tbody className="divide-y divide-slate-100">{alerts.map((alert) => <tr key={alert.id}>
              <td className="table-cell"><Link className="font-semibold text-brand-700 hover:underline" to={`/alerts/${alert.id}`}>{alert.title}</Link></td>
              <td className="table-cell font-mono">{alert.source_ip ?? "Multiple"}</td>
              <td className="table-cell"><SeverityBadge severity={alert.severity} /></td>
              <td className="table-cell font-semibold">{alert.risk_score}/100</td>
              <td className="table-cell">{alert.event_count}</td>
              <td className="table-cell whitespace-nowrap">{formatDate(alert.last_seen)}</td>
              <td className="table-cell">{alert.status}</td>
            </tr>)}</tbody>
          </table>
        </div>
      )}
    </div>
  );
}
