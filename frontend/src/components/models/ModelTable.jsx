import { Link } from 'react-router-dom'
import { formatDate, formatMetric, getStatusBadgeClass } from '../../utils/formatters'

export default function ModelTable({ models = [] }) {
  return (
    <div className="card-surface overflow-hidden">
      <div className="overflow-x-auto">
        <table className="w-full text-sm text-left">
          <thead className="bg-slate-50 dark:bg-slate-900/60 text-xs uppercase text-slate-500 dark:text-slate-400 border-b border-slate-200 dark:border-slate-800">
            <tr>
              <th className="px-4 py-3">Model Name</th>
              <th className="px-4 py-3">Latest Version</th>
              <th className="px-4 py-3">Stage</th>
              <th className="px-4 py-3">Task Type</th>
              <th className="px-4 py-3">Best Metric</th>
              <th className="px-4 py-3">Created</th>
              <th className="px-4 py-3 text-right">Action</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-slate-100 dark:divide-slate-800">
            {models.map((m) => {
              const latest = m.versions?.[0]
              return (
                <tr key={m.id} className="hover:bg-slate-50/70 dark:hover:bg-slate-800/40">
                  <td className="px-4 py-3 font-medium">{m.name}</td>
                  <td className="px-4 py-3 font-mono text-xs">v{m.latest_version}</td>
                  <td className="px-4 py-3">
                    <span
                      className={`px-2 py-0.5 text-[11px] font-medium rounded-full border ${getStatusBadgeClass(
                        latest?.stage
                      )}`}
                    >
                      {latest?.stage || 'None'}
                    </span>
                  </td>
                  <td className="px-4 py-3 capitalize">{m.task_type}</td>
                  <td className="px-4 py-3 font-mono text-xs text-emerald-500">
                    {m.best_metric_value !== null && m.best_metric_value !== undefined
                      ? `${m.best_metric_name}: ${formatMetric(m.best_metric_value)}`
                      : '—'}
                  </td>
                  <td className="px-4 py-3 text-xs text-slate-500">{formatDate(m.created_at)}</td>
                  <td className="px-4 py-3 text-right">
                    <Link
                      to={`/models/${encodeURIComponent(m.name)}`}
                      className="text-xs font-medium text-indigo-500 hover:underline"
                    >
                      Inspect
                    </Link>
                  </td>
                </tr>
              )
            })}
          </tbody>
        </table>
      </div>
    </div>
  )
}
