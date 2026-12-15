import { ArrowRight } from 'lucide-react'
import { Link } from 'react-router-dom'
import { formatDate, formatMetric, getStatusBadgeClass } from '../../utils/formatters'

export default function RecentExperiments({ experiments = [] }) {
  return (
    <div className="card-surface p-5">
      <div className="flex items-center justify-between mb-4">
        <div>
          <h3 className="text-sm font-semibold">Recent Experiments</h3>
          <p className="text-xs text-slate-500 dark:text-slate-400">
            Latest tracked ML experiments
          </p>
        </div>
        <Link
          to="/experiments"
          className="inline-flex items-center gap-1 text-xs font-medium text-indigo-500 hover:text-indigo-400"
        >
          View all <ArrowRight className="w-3.5 h-3.5" />
        </Link>
      </div>

      {experiments.length === 0 ? (
        <p className="text-xs text-slate-400 py-6 text-center">No experiments created yet.</p>
      ) : (
        <div className="space-y-3">
          {experiments.slice(0, 5).map((exp) => (
            <Link
              key={exp.id}
              to={`/experiments/${exp.id}`}
              className="flex items-center justify-between p-3 rounded-lg border border-slate-100 dark:border-slate-800 hover:bg-slate-50 dark:hover:bg-slate-800/60 transition-colors"
            >
              <div className="min-w-0">
                <p className="text-sm font-medium truncate">{exp.name}</p>
                <p className="text-xs text-slate-500 dark:text-slate-400">
                  {exp.task_type} &bull; {exp.run_count} runs &bull; {formatDate(exp.updated_at)}
                </p>
              </div>
              <div className="flex items-center gap-2 shrink-0">
                {exp.best_metric_value !== null && exp.best_metric_value !== undefined && (
                  <span className="text-xs font-mono font-semibold text-indigo-500">
                    {exp.best_metric_name}: {formatMetric(exp.best_metric_value)}
                  </span>
                )}
                <span
                  className={`px-2 py-0.5 text-[11px] font-medium rounded-full border ${getStatusBadgeClass(
                    exp.status
                  )}`}
                >
                  {exp.status}
                </span>
              </div>
            </Link>
          ))}
        </div>
      )}
    </div>
  )
}
