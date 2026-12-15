import { Award } from 'lucide-react'
import { formatMetric } from '../../utils/formatters'

export default function RunComparison({ comparison }) {
  if (!comparison) return null
  const { runs = [], parameter_diffs = [], best_run_id } = comparison

  return (
    <div className="space-y-6">
      <div className="card-surface p-5 border-emerald-500/30 bg-emerald-500/5 flex items-center justify-between gap-4">
        <div className="flex items-center gap-3">
          <div className="p-2.5 rounded-xl bg-emerald-500/20 text-emerald-500">
            <Award className="w-5 h-5" />
          </div>
          <div>
            <p className="text-xs uppercase font-semibold text-emerald-500">
              Best Performing Run
            </p>
            <p className="text-sm font-bold">
              {comparison.best_algorithm} &bull;{' '}
              <span className="font-mono">{best_run_id?.slice(0, 12)}</span>
            </p>
          </div>
        </div>
        <div className="text-right">
          <p className="text-xs text-slate-400">{comparison.best_metric_name}</p>
          <p className="text-xl font-bold font-mono text-emerald-500">
            {formatMetric(comparison.best_metric_value)}
          </p>
        </div>
      </div>

      <div className="card-surface overflow-hidden">
        <div className="px-5 py-3.5 border-b border-slate-200 dark:border-slate-800">
          <h3 className="text-sm font-semibold">Metric Comparison Matrix</h3>
        </div>
        <div className="overflow-x-auto">
          <table className="w-full text-sm text-left">
            <thead className="bg-slate-50 dark:bg-slate-900/60 text-xs uppercase text-slate-500 border-b border-slate-200 dark:border-slate-800">
              <tr>
                <th className="px-4 py-3">Algorithm</th>
                <th className="px-4 py-3">Run ID</th>
                <th className="px-4 py-3">Accuracy / Primary</th>
                <th className="px-4 py-3">Precision</th>
                <th className="px-4 py-3">Recall</th>
                <th className="px-4 py-3">F1 Score</th>
                <th className="px-4 py-3">Exec Time (s)</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-100 dark:divide-slate-800">
              {runs.map((r) => {
                const isBest = r.run_id === best_run_id
                return (
                  <tr
                    key={r.run_id}
                    className={isBest ? 'bg-emerald-500/5 font-medium' : ''}
                  >
                    <td className="px-4 py-3">
                      <div className="flex items-center gap-2">
                        <span>{r.algorithm}</span>
                        {isBest && (
                          <span className="px-1.5 py-0.5 text-[10px] font-bold rounded bg-emerald-500 text-white">
                            BEST
                          </span>
                        )}
                      </div>
                    </td>
                    <td className="px-4 py-3 font-mono text-xs">{r.run_id.slice(0, 10)}</td>
                    <td className="px-4 py-3 font-mono text-xs">
                      {formatMetric(r.metrics?.accuracy ?? r.primary_metric_value)}
                    </td>
                    <td className="px-4 py-3 font-mono text-xs">
                      {formatMetric(r.metrics?.precision)}
                    </td>
                    <td className="px-4 py-3 font-mono text-xs">
                      {formatMetric(r.metrics?.recall)}
                    </td>
                    <td className="px-4 py-3 font-mono text-xs">
                      {formatMetric(r.metrics?.f1_score)}
                    </td>
                    <td className="px-4 py-3 font-mono text-xs">{r.execution_time}s</td>
                  </tr>
                )
              })}
            </tbody>
          </table>
        </div>
      </div>

      <div className="card-surface overflow-hidden">
        <div className="px-5 py-3.5 border-b border-slate-200 dark:border-slate-800">
          <h3 className="text-sm font-semibold">Parameter Differences</h3>
        </div>
        <div className="overflow-x-auto">
          <table className="w-full text-xs text-left">
            <thead className="bg-slate-50 dark:bg-slate-900/60 uppercase text-slate-500 border-b border-slate-200 dark:border-slate-800">
              <tr>
                <th className="px-4 py-3">Parameter</th>
                {runs.map((r) => (
                  <th key={r.run_id} className="px-4 py-3">
                    {r.algorithm} ({r.run_id.slice(0, 6)})
                  </th>
                ))}
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-100 dark:divide-slate-800">
              {parameter_diffs.map((diff) => (
                <tr
                  key={diff.parameter}
                  className={diff.is_different ? 'bg-amber-500/5' : ''}
                >
                  <td className="px-4 py-2.5 font-mono font-semibold">
                    {diff.parameter}
                    {diff.is_different && (
                      <span className="ml-2 text-[10px] text-amber-500">DIFF</span>
                    )}
                  </td>
                  {runs.map((r) => (
                    <td key={r.run_id} className="px-4 py-2.5 font-mono">
                      {diff.values[r.run_id]}
                    </td>
                  ))}
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  )
}
