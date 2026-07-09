import { useEffect, useState } from "react";

import { ErrorState, LoadingState } from "../components/PageState";
import { SeverityBadge } from "../components/SeverityBadge";
import { api } from "../services/api";
import type { DetectionRule } from "../types";
import { PageHeading } from "./DashboardPage";

export function RulesPage() {
  const [rules, setRules] = useState<DetectionRule[] | null>(null);
  const [error, setError] = useState("");
  useEffect(() => { api<DetectionRule[]>("/detection-rules").then(setRules).catch((reason: Error) => setError(reason.message)); }, []);
  return (
    <div className="space-y-6">
      <PageHeading title="Detection rules" description="Read-only, explainable rules used for uploaded log events." />
      {error ? <ErrorState message={error} /> : !rules ? <LoadingState /> : (
        <div className="grid gap-4 lg:grid-cols-2">{rules.map((rule) => (
          <article className="card p-5" key={rule.id}>
            <div className="flex items-start justify-between gap-3"><div><p className="text-xs font-semibold tracking-wide text-slate-500">{rule.code}</p><h2 className="mt-1 font-semibold text-slate-900">{rule.name}</h2></div><SeverityBadge severity={rule.severity} /></div>
            <p className="mt-3 text-sm leading-6 text-slate-600">{rule.description}</p>
            <div className="mt-4 flex gap-5 text-sm"><span><strong>{rule.threshold}</strong> threshold</span><span><strong>{rule.time_window_minutes}</strong> min window</span><span className={rule.enabled ? "text-emerald-700" : "text-slate-500"}>{rule.enabled ? "Enabled" : "Disabled"}</span></div>
          </article>
        ))}</div>
      )}
    </div>
  );
}
