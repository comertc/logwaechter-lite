import { useEffect, useState } from "react";
import { Link } from "react-router-dom";

import { EmptyState, ErrorState, LoadingState } from "../components/PageState";
import { SeverityBadge } from "../components/SeverityBadge";
import { api } from "../services/api";
import type { DashboardSummary } from "../types";
import { formatDate } from "../utils/format";

export function DashboardPage() {
  const [data, setData] = useState<DashboardSummary | null>(null);
  const [error, setError] = useState("");

  useEffect(() => {
    api<DashboardSummary>("/dashboard/summary").then(setData).catch((reason: Error) => setError(reason.message));
  }, []);

  if (error) return <ErrorState message={error} />;
  if (!data) return <LoadingState />;

  const cards = [
    ["Total events", data.total_events],
    ["Failed logins", data.failed_logins],
    ["Unauthorized access", data.unauthorized_access_attempts],
    ["Suspicious IPs", data.suspicious_ips],
    ["High risk alerts", data.high_alerts],
  ];
  const maxActivity = Math.max(...data.events_last_24_hours.map((item) => item.event_count), 1);

  return (
    <div className="space-y-6">
      <PageHeading title="Security overview" description="A summary of your imported application logs." />
      <div className="grid gap-4 sm:grid-cols-2 xl:grid-cols-5">
        {cards.map(([label, value]) => (
          <div className="card p-5" key={label}>
            <p className="text-sm font-medium text-slate-500">{label}</p>
            <p className="mt-2 text-3xl font-bold text-slate-900">{value}</p>
          </div>
        ))}
      </div>
      {data.total_events === 0 ? (
        <div className="card p-8 text-center">
          <h2 className="font-semibold text-slate-900">No log data yet</h2>
          <p className="mt-2 text-sm text-slate-600">Load safe demo data or upload a CSV/JSON file.</p>
          <Link className="btn-primary mt-4" to="/import">Import logs</Link>
        </div>
      ) : (
        <div className="grid gap-6 xl:grid-cols-3">
          <section className="card overflow-hidden xl:col-span-2">
            <div className="border-b border-slate-200 px-5 py-4">
              <h2 className="font-semibold text-slate-900">Recent alerts</h2>
            </div>
            {data.recent_alerts.length === 0 ? <EmptyState message="No alerts detected." /> : (
              <div className="divide-y divide-slate-100">
                {data.recent_alerts.map((alert) => (
                  <Link className="flex items-center justify-between gap-4 p-5 hover:bg-slate-50" to={`/alerts/${alert.id}`} key={alert.id}>
                    <div>
                      <p className="font-medium text-slate-900">{alert.title}</p>
                      <p className="mt-1 text-xs text-slate-500">{alert.source_ip ?? "Multiple IPs"} · {formatDate(alert.created_at)}</p>
                    </div>
                    <SeverityBadge severity={alert.severity} />
                  </Link>
                ))}
              </div>
            )}
          </section>
          <section className="card p-5">
            <h2 className="font-semibold text-slate-900">Top source IPs</h2>
            <div className="mt-4 space-y-3">
              {data.top_source_ips.map((item) => (
                <div className="flex items-center justify-between text-sm" key={item.source_ip}>
                  <span className="font-mono text-slate-700">{item.source_ip}</span>
                  <span className="rounded bg-slate-100 px-2 py-1 font-semibold">{item.alert_count}</span>
                </div>
              ))}
            </div>
          </section>
          <section className="card p-5 xl:col-span-3">
            <h2 className="font-semibold text-slate-900">Last 24 hours activity</h2>
            <div className="mt-5 flex h-36 items-end gap-2 overflow-x-auto">
              {data.events_last_24_hours.length === 0 ? <p className="text-sm text-slate-500">No recent activity.</p> : data.events_last_24_hours.map((item) => (
                <div className="flex min-w-14 flex-1 flex-col items-center gap-2" key={item.hour}>
                  <span className="text-xs font-semibold">{item.event_count}</span>
                  <div className="w-full rounded-t bg-brand-600" style={{ height: `${Math.max(8, (item.event_count / maxActivity) * 88)}px` }} />
                  <span className="text-xs text-slate-500">{new Date(item.hour).getHours().toString().padStart(2, "0")}:00</span>
                </div>
              ))}
            </div>
          </section>
        </div>
      )}
    </div>
  );
}

export function PageHeading({ title, description }: { title: string; description: string }) {
  return <header><h1 className="text-2xl font-bold text-slate-900">{title}</h1><p className="mt-1 text-sm text-slate-600">{description}</p></header>;
}
