import { formatDate, formatMetric, getStatusBadgeClass } from '../../utils/formatters'

export default function RunDetails({ run }) {
  if (!run) return null
  const paramEntries = Object.entries(run.parameters || {})
  const metricEntries = Object.entries(run.metrics || {})
  const tagEntries = Object.entries(run.tags || {})

  return (
    <div className="space-y-6">
      <div className="card-surface p-5 grid grid-cols-1 md:grid-cols-3 gap-4 text-sm">
        <div>
          <p className="text-xs text-slate-400">MLflow Run ID</p>
          <p className="font-mono text-xs mt-1 break-all">{run.run_id}</p>
        </div>
        <div>
          <p className="text-xs text-slate-400">Algorithm &amp; Dataset</p>
          <p className="font-semibold mt-1">{run.algorithm}</p>
          <p className="text-xs text-slate-500">{run.dataset_name}</p>
        </div>
        <div>
          <p className="text-xs text-slate-400">Status &amp; Timing</p>
          <div className="flex items-center gap-2 mt-1">
            <span
              className={`px-2 py-0.5 text-[11px] font-medium rounded-full border ${getStatusBadgeClass(
                run.status
              )}`}
            >
              {run.status}
            </span>
            <span className="font-mono text-xs">{run.execution_time}s</span>
          </div>
          <p className="text-[11px] text-slate-400 mt-1">
            {formatDate(run.started_at)} &rarr; {formatDate(run.ended_at)}
          </p>
        </div>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <div className="card-surface p-5">
          <h3 className="text-sm font-semibold mb-3">Logged Parameters</h3>
          <div className="divide-y divide-slate-100 dark:divide-slate-800 text-xs">
            {paramEntries.map(([k, v]) => (
              <div key={k} className="py-2 flex justify-between gap-4">
                <span className="text-slate-500 font-mono">{k}</span>
                <span className="font-mono font-medium">{String(v)}</span>
              </div>
            ))}
          </div>
        </div>

        <div className="card-surface p-5">
          <h3 className="text-sm font-semibold mb-3">Evaluation Metrics</h3>
          <div className="divide-y divide-slate-100 dark:divide-slate-800 text-xs">
            {metricEntries.map(([k, v]) => (
              <div key={k} className="py-2 flex justify-between gap-4">
                <span className="text-slate-500 font-mono">{k}</span>
                <span className="font-mono font-semibold text-emerald-500">{formatMetric(v)}</span>
              </div>
            ))}
          </div>
        </div>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <div className="card-surface p-5">
          <h3 className="text-sm font-semibold mb-3">Run Tags &amp; Model Info</h3>
          <div className="flex flex-wrap gap-2 mb-4">
            {tagEntries.map(([k, v]) => (
              <span
                key={k}
                className="px-2.5 py-1 rounded-md bg-slate-100 dark:bg-slate-800 text-xs font-mono"
              >
                {k}: {String(v)}
              </span>
            ))}
          </div>
          <p className="text-xs text-slate-400">Model URI</p>
          <p className="font-mono text-xs mt-1 break-all text-indigo-400">
            {run.model_uri || '—'}
          </p>
          <p className="text-xs text-slate-400 mt-3">Artifact URI</p>
          <p className="font-mono text-xs mt-1 break-all">{run.artifact_uri || '—'}</p>
        </div>

        <div className="card-surface p-5">
          <h3 className="text-sm font-semibold mb-3">Training Logs</h3>
          <pre className="p-3 rounded-lg bg-slate-950 text-emerald-300 font-mono text-xs whitespace-pre-wrap max-h-60 overflow-y-auto">
            {run.logs || 'No training logs recorded.'}
          </pre>
        </div>
      </div>
    </div>
  )
}
