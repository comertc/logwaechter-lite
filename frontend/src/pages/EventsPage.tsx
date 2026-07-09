import { useCallback, useEffect, useState } from "react";

import { EmptyState, ErrorState, LoadingState } from "../components/PageState";
import { api } from "../services/api";
import type { LogEvent } from "../types";
import { formatDate } from "../utils/format";
import { PageHeading } from "./DashboardPage";

interface EventPage { items: LogEvent[]; total: number; page: number; page_size: number }

export function EventsPage() {
  const [data, setData] = useState<EventPage | null>(null);
  const [filters, setFilters] = useState({ ip: "", type: "", status: "" });
  const [page, setPage] = useState(1);
  const [error, setError] = useState("");

  const load = useCallback(() => {
    const params = new URLSearchParams({ page: String(page), page_size: "25" });
    if (filters.ip) params.set("ip_address", filters.ip);
    if (filters.type) params.set("event_type", filters.type);
    if (filters.status) params.set("http_status", filters.status);
    setError("");
    api<EventPage>(`/events?${params}`).then(setData).catch((reason: Error) => setError(reason.message));
  }, [filters, page]);

  useEffect(load, [load]);

  return (
    <div className="space-y-6">
      <PageHeading title="Log events" description="Browse valid imported events. Results are limited to your account." />
      <div className="card grid gap-3 p-4 sm:grid-cols-4">
        <input className="field" placeholder="IP address" value={filters.ip} onChange={(event) => { setPage(1); setFilters({ ...filters, ip: event.target.value }); }} />
        <select className="field" value={filters.type} onChange={(event) => { setPage(1); setFilters({ ...filters, type: event.target.value }); }}>
          <option value="">All event types</option>
          {["LOGIN_SUCCESS", "LOGIN_FAILED", "UNAUTHORIZED_ACCESS", "NOT_FOUND", "REQUEST"].map((type) => <option key={type}>{type}</option>)}
        </select>
        <input className="field" type="number" placeholder="HTTP status" value={filters.status} onChange={(event) => { setPage(1); setFilters({ ...filters, status: event.target.value }); }} />
        <button type="button" className="btn-secondary" onClick={() => { setFilters({ ip: "", type: "", status: "" }); setPage(1); }}>Clear filters</button>
      </div>
      {error ? <ErrorState message={error} /> : !data ? <LoadingState /> : data.items.length === 0 ? <EmptyState message="No events match these filters." /> : (
        <>
          <div className="card overflow-x-auto">
            <table className="w-full min-w-[1000px]">
              <thead className="border-b border-slate-200 bg-slate-50 text-xs uppercase tracking-wide text-slate-500">
                <tr>{["Timestamp", "IP address", "Event type", "Username", "Endpoint", "Status", "User agent"].map((label) => <th className="table-cell" key={label}>{label}</th>)}</tr>
              </thead>
              <tbody className="divide-y divide-slate-100">
                {data.items.map((event) => <tr key={event.id}>
                  <td className="table-cell whitespace-nowrap text-slate-600">{formatDate(event.timestamp)}</td>
                  <td className="table-cell font-mono">{event.ip_address}</td>
                  <td className="table-cell font-medium">{event.event_type}</td>
                  <td className="table-cell">{event.username ?? "—"}</td>
                  <td className="table-cell font-mono text-xs">{event.endpoint}</td>
                  <td className="table-cell">{event.http_status}</td>
                  <td className="table-cell max-w-48 truncate">{event.user_agent ?? "—"}</td>
                </tr>)}
              </tbody>
            </table>
          </div>
          <div className="flex items-center justify-between text-sm text-slate-600">
            <span>{data.total} events</span>
            <div className="flex gap-2"><button type="button" className="btn-secondary" disabled={page === 1} onClick={() => setPage(page - 1)}>Previous</button><button type="button" className="btn-secondary" disabled={page * data.page_size >= data.total} onClick={() => setPage(page + 1)}>Next</button></div>
          </div>
        </>
      )}
    </div>
  );
}
