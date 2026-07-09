import { useState, type FormEvent } from "react";

import { ErrorState } from "../components/PageState";
import { api } from "../services/api";
import type { ImportResult } from "../types";
import { PageHeading } from "./DashboardPage";

const MAX_UPLOAD_BYTES = 5 * 1024 * 1024;

export function ImportPage() {
  const [file, setFile] = useState<File | null>(null);
  const [result, setResult] = useState<ImportResult | null>(null);
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);

  const upload = async (event: FormEvent) => {
    event.preventDefault();
    if (!file) return;
    const body = new FormData();
    body.append("file", file);
    await execute(() => api<ImportResult>("/imports/upload", { method: "POST", body }));
  };

  const selectFile = (selectedFile: File | null) => {
    setResult(null);
    if (selectedFile && selectedFile.size > MAX_UPLOAD_BYTES) {
      setFile(null);
      setError("The selected file exceeds the 5 MB upload limit.");
      return;
    }
    setError("");
    setFile(selectedFile);
  };

  const execute = async (request: () => Promise<ImportResult>) => {
    setLoading(true);
    setError("");
    setResult(null);
    try {
      setResult(await request());
    } catch (reason) {
      setError(reason instanceof Error ? reason.message : "Import failed.");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="space-y-6">
      <PageHeading title="Import logs" description="Upload UTF-8 CSV or JSON files up to 5 MB, or use reserved-address demo data." />
      {error && <ErrorState message={error} />}
      <div className="grid gap-6 lg:grid-cols-2">
        <form className="card p-6" onSubmit={upload}>
          <h2 className="font-semibold text-slate-900">Upload a file</h2>
          <p className="mt-1 text-sm text-slate-600">Invalid rows are counted without discarding valid rows.</p>
          <label className="mt-5 block">
            <span className="label">CSV or JSON file</span>
            <span className="flex flex-wrap items-center gap-3">
              <span className="btn-secondary">Choose file</span>
              <span className="text-sm text-slate-500" aria-live="polite">
                {file ? file.name : "No file chosen"}
              </span>
            </span>
            <input
              className="sr-only"
              type="file"
              accept=".csv,.json"
              onChange={(event) => selectFile(event.target.files?.[0] ?? null)}
            />
          </label>
          {file && <p className="mt-3 text-xs text-slate-500">{(file.size / 1024).toFixed(1)} KB</p>}
          <button className="btn-primary mt-5" disabled={loading || !file}>Import and analyze</button>
        </form>
        <section className="card p-6">
          <h2 className="font-semibold text-slate-900">Safe demo data</h2>
          <p className="mt-1 text-sm leading-6 text-slate-600">Creates synthetic normal traffic and explainable alert scenarios using documentation-only IP ranges.</p>
          <button className="btn-secondary mt-5" disabled={loading} onClick={() => execute(() => api<ImportResult>("/imports/demo", { method: "POST" }))}>
            Load demo data
          </button>
        </section>
      </div>
      {loading && <div className="card p-5 text-sm text-slate-600">Validating and analyzing events…</div>}
      {result && (
        <section className="card p-6">
          <h2 className="font-semibold text-slate-900">Import completed</h2>
          <div className="mt-4 grid gap-4 sm:grid-cols-4">
            {[["Total rows", result.total_rows], ["Valid rows", result.valid_rows], ["Invalid rows", result.invalid_rows], ["Alerts created", result.alerts_created]].map(([label, value]) => (
              <div className="rounded-lg bg-slate-50 p-4" key={label}><p className="text-xs font-medium uppercase tracking-wide text-slate-500">{label}</p><p className="mt-1 text-2xl font-bold">{value}</p></div>
            ))}
          </div>
        </section>
      )}
    </div>
  );
}
