import { useEffect, useState } from "react";
import { Link, useParams } from "react-router-dom";

import { ErrorState, LoadingState } from "../components/PageState";
import { SeverityBadge } from "../components/SeverityBadge";
import { api } from "../services/api";
import type { Alert, AlertStatus, LogEvent } from "../types";
import { formatDate } from "../utils/format";

interface Detail extends Alert { related_events: LogEvent[]; recommended_actions: string[] }

export function AlertDetailPage() {
  const { id } = useParams();
  const [alert, setAlert] = useState<Detail | null>(null);
  const [error, setError] = useState("");
  useEffect(() => { api<Detail>(`/alerts/${id}`).then(setAlert).catch((reason: Error) => setError(reason.message)); }, [id]);

  const updateStatus = async (status: AlertStatus) => {
    try {
      const updated = await api<Alert>(`/alerts/${id}/status`, { method: "PATCH", body: JSON.stringify({ status }) });
      setAlert((current) => current ? { ...current, status: updated.status } : current);
    } catch (reason) {
      setError(reason instanceof Error ? reason.message : "Status update failed.");
    }
  };

  if (error) return <ErrorState message={error} />;
  if (!alert) return <LoadingState />;
  return (
    <div className="space-y-6">
      <Link className="text-sm font-semibold text-brand-700 hover:underline" to="/alerts">← Back to alerts</Link>
      <section className="card p-6">
        <div className="flex flex-wrap items-start justify-between gap-4">
          <div><p className="text-sm font-medium text-slate-500">{alert.rule_name}</p><h1 className="mt-1 text-2xl font-bold text-slate-900">{alert.title}</h1></div>
          <SeverityBadge severity={alert.severity} />
        </div>
        <p className="mt-4 max-w-3xl text-sm leading-6 text-slate-600">{alert.description}</p>
        <dl className="mt-6 grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
          {[["Risk score", `${alert.risk_score}/100`], ["Source IP", alert.source_ip ?? "Multiple IPs"], ["Event count", alert.event_count], ["First seen", formatDate(alert.first_seen)], ["Last seen", formatDate(alert.last_seen)], ["Status", alert.status], ["Rule code", alert.rule_code]].map(([term, value]) => <div key={term}><dt className="text-xs font-medium uppercase tracking-wide text-slate-500">{term}</dt><dd className="mt-1 font-medium text-slate-900">{value}</dd></div>)}
        </dl>
        <div className="mt-6 flex flex-wrap gap-2">{(["OPEN", "REVIEWED", "DISMISSED"] as AlertStatus[]).map((status) => <button type="button" className={alert.status === status ? "btn-primary" : "btn-secondary"} key={status} onClick={() => updateStatus(status)}>{status}</button>)}</div>
      </section>
      <section className="card p-6"><h2 className="font-semibold text-slate-900">Recommended defensive actions</h2><ul className="mt-3 list-disc space-y-2 pl-5 text-sm text-slate-600">{alert.recommended_actions.map((action) => <li key={action}>{action}</li>)}</ul></section>
      <section className="card overflow-x-auto"><div className="border-b border-slate-200 p-5"><h2 className="font-semibold text-slate-900">Related events</h2></div><table className="w-full min-w-[700px]"><thead className="bg-slate-50 text-xs uppercase text-slate-500"><tr>{["Timestamp", "IP address", "Event", "Endpoint", "Status"].map((label) => <th className="table-cell" key={label}>{label}</th>)}</tr></thead><tbody className="divide-y divide-slate-100">{alert.related_events.map((event) => <tr key={event.id}><td className="table-cell">{formatDate(event.timestamp)}</td><td className="table-cell font-mono">{event.ip_address}</td><td className="table-cell">{event.event_type}</td><td className="table-cell font-mono text-xs">{event.endpoint}</td><td className="table-cell">{event.http_status}</td></tr>)}</tbody></table></section>
    </div>
  );
}
