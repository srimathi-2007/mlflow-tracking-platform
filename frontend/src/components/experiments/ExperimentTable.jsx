import { ArrowUpDown, Trash2 } from 'lucide-react'
import { Link } from 'react-router-dom'
import { formatDate, formatMetric, getStatusBadgeClass } from '../../utils/formatters'

export default function ExperimentTable({
  experiments = [],
  sortField,
  sortDir,
  onSort,
  onDelete,
}) {
  const SortHeader = ({ field, label }) => (
    <th
      onClick={() => onSort && onSort(field)}
      className="px-4 py-3 cursor-pointer select-none hover:text-slate-900 dark:hover:text-white"
    >
      <div className="inline-flex items-center gap-1">
        {label}
        {onSort && (
          <ArrowUpDown
            className={`w-3 h-3 ${sortField === field ? 'text-indigo-500' : 'opacity-40'}`}
          />
        )}
      </div>
    </th>
  )

  return (
    <div className="card-surface overflow-hidden">
      <div className="overflow-x-auto">
        <table className="w-full text-sm text-left">
          <thead className="bg-slate-50 dark:bg-slate-900/60 text-xs uppercase text-slate-500 dark:text-slate-400 border-b border-slate-200 dark:border-slate-800">
            <tr>
              <SortHeader field="name" label="Experiment Name" />
              <SortHeader field="task_type" label="Task" />
              <SortHeader field="status" label="Status" />
              <SortHeader field="run_count" label="Runs" />
              <th className="px-4 py-3">Best Score</th>
              <SortHeader field="updated_at" label="Last Updated" />
              <th className="px-4 py-3 text-right">Actions</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-slate-100 dark:divide-slate-800">
            {experiments.map((exp) => (
              <tr key={exp.id} className="hover:bg-slate-50/70 dark:hover:bg-slate-800/40">
                <td className="px-4 py-3">
                  <Link
                    to={`/experiments/${exp.id}`}
                    className="font-semibold text-slate-900 dark:text-white hover:text-indigo-500"
                  >
                    {exp.name}
                  </Link>
                  <p className="text-xs text-slate-500 dark:text-slate-400 line-clamp-1">
                    {exp.description || '—'}
                  </p>
                </td>
                <td className="px-4 py-3 capitalize text-xs">{exp.task_type}</td>
                <td className="px-4 py-3">
                  <span
                    className={`px-2 py-0.5 text-[11px] font-medium rounded-full border ${getStatusBadgeClass(
                      exp.status
                    )}`}
                  >
                    {exp.status}
                  </span>
                </td>
                <td className="px-4 py-3 font-mono text-xs">{exp.run_count}</td>
                <td className="px-4 py-3 font-mono text-xs text-emerald-500">
                  {exp.best_metric_value !== null && exp.best_metric_value !== undefined
                    ? `${exp.best_metric_name}: ${formatMetric(exp.best_metric_value)}`
                    : '—'}
                </td>
                <td className="px-4 py-3 text-xs text-slate-500">{formatDate(exp.updated_at)}</td>
                <td className="px-4 py-3 text-right">
                  <div className="inline-flex items-center gap-2">
                    <Link
                      to={`/experiments/${exp.id}`}
                      className="text-xs font-medium text-indigo-500 hover:underline"
                    >
                      Details
                    </Link>
                    {onDelete && (
                      <button
                        onClick={() => onDelete(exp)}
                        className="p-1 text-slate-400 hover:text-rose-500"
                        title="Delete"
                      >
                        <Trash2 className="w-4 h-4" />
                      </button>
                    )}
                  </div>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  )
}
