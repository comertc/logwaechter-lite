export function LoadingState() {
  return (
    <div role="status" className="card p-8 text-center text-sm text-slate-500">
      Loading data…
    </div>
  );
}

export function ErrorState({ message }: { message: string }) {
  return (
    <div role="alert" className="rounded-lg border border-red-200 bg-red-50 p-4 text-sm text-red-700">
      {message}
    </div>
  );
}

export function EmptyState({ message }: { message: string }) {
  return <div className="card p-8 text-center text-sm text-slate-500">{message}</div>;
}
