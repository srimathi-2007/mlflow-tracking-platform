import { Boxes, ArrowRight } from 'lucide-react'
import { Link } from 'react-router-dom'
import { formatDate, formatMetric, getStatusBadgeClass } from '../../utils/formatters'

export default function ModelCard({ model }) {
  const latest = model.versions?.[0]
  return (
    <div className="card-surface p-5 flex flex-col justify-between gap-4 hover:border-indigo-500/40 transition-colors">
      <div className="flex items-start justify-between gap-3">
        <div className="flex items-center gap-3 min-w-0">
          <div className="p-2.5 rounded-xl bg-indigo-500/10 text-indigo-500">
            <Boxes className="w-5 h-5" />
          </div>
          <div className="min-w-0">
            <h3 className="text-sm font-semibold truncate">{model.name}</h3>
            <p className="text-xs text-slate-500 dark:text-slate-400">
              v{model.latest_version} &bull; {model.task_type}
            </p>
          </div>
        </div>
        {latest && (
          <span
            className={`px-2 py-0.5 text-[11px] font-medium rounded-full border ${getStatusBadgeClass(
              latest.stage
            )}`}
          >
            {latest.stage}
          </span>
        )}
      </div>

      <p className="text-xs text-slate-500 dark:text-slate-400 line-clamp-2">
        {model.description || 'Registered MLflow model artifact.'}
      </p>

      <div className="flex items-center justify-between pt-3 border-t border-slate-100 dark:border-slate-800 text-xs">
        <div>
          <span className="text-slate-400">Best Score: </span>
          <span className="font-mono font-semibold text-emerald-500">
            {model.best_metric_value !== null && model.best_metric_value !== undefined
              ? `${model.best_metric_name}: ${formatMetric(model.best_metric_value)}`
              : '—'}
          </span>
        </div>
        <Link
          to={`/models/${encodeURIComponent(model.name)}`}
          className="inline-flex items-center gap-1 text-indigo-500 hover:text-indigo-400 font-medium"
        >
          Details <ArrowRight className="w-3.5 h-3.5" />
        </Link>
      </div>
      <p className="text-[11px] text-slate-400">Created {formatDate(model.created_at)}</p>
    </div>
  )
}
