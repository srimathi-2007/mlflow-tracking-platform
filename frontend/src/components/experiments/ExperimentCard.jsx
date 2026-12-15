import { ArrowRight, FlaskConical, Trash2 } from 'lucide-react'
import { Link } from 'react-router-dom'
import { formatDate, formatMetric, getStatusBadgeClass } from '../../utils/formatters'

export default function ExperimentCard({ experiment, onDelete }) {
  return (
    <div className="card-surface p-5 flex flex-col justify-between gap-4 hover:border-indigo-500/40 transition-colors">
      <div className="flex items-start justify-between gap-3">
        <div className="flex items-center gap-3 min-w-0">
          <div className="p-2.5 rounded-xl bg-indigo-500/10 text-indigo-500 shrink-0">
            <FlaskConical className="w-5 h-5" />
          </div>
          <div className="min-w-0">
            <h3 className="text-sm font-semibold truncate">{experiment.name}</h3>
            <p className="text-xs text-slate-500 dark:text-slate-400 capitalize">
              {experiment.task_type} &bull; {experiment.run_count} runs
            </p>
          </div>
        </div>
        <span
          className={`px-2 py-0.5 text-[11px] font-medium rounded-full border shrink-0 ${getStatusBadgeClass(
            experiment.status
          )}`}
        >
          {experiment.status}
        </span>
      </div>

      <p className="text-xs text-slate-500 dark:text-slate-400 line-clamp-2">
        {experiment.description || 'MLflow tracked machine learning experiment.'}
      </p>

      <div className="flex items-center justify-between pt-3 border-t border-slate-100 dark:border-slate-800 text-xs">
        <div>
          {experiment.best_metric_value !== null && experiment.best_metric_value !== undefined ? (
            <span className="font-mono font-semibold text-emerald-500">
              {experiment.best_metric_name}: {formatMetric(experiment.best_metric_value)}
            </span>
          ) : (
            <span className="text-slate-400">No runs yet</span>
          )}
        </div>
        <div className="flex items-center gap-2">
          {onDelete && (
            <button
              onClick={() => onDelete(experiment)}
              className="p-1.5 rounded-lg text-slate-400 hover:text-rose-500 hover:bg-rose-500/10"
              title="Delete experiment"
            >
              <Trash2 className="w-4 h-4" />
            </button>
          )}
          <Link
            to={`/experiments/${experiment.id}`}
            className="inline-flex items-center gap-1 text-indigo-500 hover:text-indigo-400 font-medium"
          >
            Open <ArrowRight className="w-3.5 h-3.5" />
          </Link>
        </div>
      </div>

      <p className="text-[11px] text-slate-400">Updated {formatDate(experiment.updated_at)}</p>
    </div>
  )
}
