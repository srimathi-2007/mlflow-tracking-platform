import { MODEL_STAGES } from '../../utils/constants'
import { formatDate, formatMetric, getStatusBadgeClass } from '../../utils/formatters'

export default function ModelVersion({ versions = [], onStageChange }) {
  return (
    <div className="card-surface overflow-hidden">
      <div className="px-5 py-4 border-b border-slate-200 dark:border-slate-800">
        <h3 className="text-sm font-semibold">Registered Model Versions</h3>
      </div>
      <div className="overflow-x-auto">
        <table className="w-full text-sm text-left">
          <thead className="bg-slate-50 dark:bg-slate-900/60 text-xs uppercase text-slate-500 border-b border-slate-200 dark:border-slate-800">
            <tr>
              <th className="px-4 py-3">Version</th>
              <th className="px-4 py-3">Algorithm</th>
              <th className="px-4 py-3">Score</th>
              <th className="px-4 py-3">Run ID</th>
              <th className="px-4 py-3">Stage</th>
              <th className="px-4 py-3">Created</th>
              <th className="px-4 py-3 text-right">Transition Stage</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-slate-100 dark:divide-slate-800">
            {versions.map((v) => (
              <tr key={v.id}>
                <td className="px-4 py-3 font-mono font-semibold">v{v.version}</td>
                <td className="px-4 py-3">{v.algorithm || '—'}</td>
                <td className="px-4 py-3 font-mono text-xs text-emerald-500">
                  {v.accuracy_or_score !== null && v.accuracy_or_score !== undefined
                    ? `${v.metric_name}: ${formatMetric(v.accuracy_or_score)}`
                    : '—'}
                </td>
                <td className="px-4 py-3 font-mono text-xs text-slate-500">
                  {v.mlflow_run_id ? v.mlflow_run_id.slice(0, 12) : '—'}
                </td>
                <td className="px-4 py-3">
                  <span
                    className={`px-2 py-0.5 text-[11px] font-medium rounded-full border ${getStatusBadgeClass(
                      v.stage
                    )}`}
                  >
                    {v.stage}
                  </span>
                </td>
                <td className="px-4 py-3 text-xs text-slate-500">{formatDate(v.created_at)}</td>
                <td className="px-4 py-3 text-right">
                  <select
                    value={v.stage}
                    onChange={(e) => onStageChange && onStageChange(v.version, e.target.value)}
                    className="px-2.5 py-1 text-xs rounded-lg border border-slate-200 dark:border-slate-700 bg-white dark:bg-slate-900"
                  >
                    {MODEL_STAGES.map((stage) => (
                      <option key={stage} value={stage}>
                        {stage}
                      </option>
                    ))}
                  </select>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  )
}
