import { useEffect, useState } from 'react'
import { Download, FileSpreadsheet, FileText } from 'lucide-react'
import ErrorMessage from '../components/common/ErrorMessage'
import Loading from '../components/common/Loading'
import { analyticsService } from '../services/analyticsService'
import { formatDate, formatMetric } from '../utils/formatters'

export default function Reports() {
  const [report, setReport] = useState(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')

  const loadReport = async () => {
    setLoading(true)
    setError('')
    try {
      const data = await analyticsService.getReportSummary()
      setReport(data)
    } catch (err) {
      setError(err.message)
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    loadReport()
  }, [])

  if (loading) return <Loading text="Generating experiment report summary..." />

  return (
    <div className="space-y-6">
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
        <div>
          <h1 className="text-2xl font-bold tracking-tight">Experiment Reports</h1>
          <p className="text-sm text-slate-500 dark:text-slate-400">
            Export model evaluation summaries as CSV or formatted PDF reports
          </p>
        </div>

        <div className="flex items-center gap-2">
          <a
            href={analyticsService.getReportExportUrl('csv')}
            className="inline-flex items-center gap-1.5 px-4 py-2 rounded-lg border border-slate-200 dark:border-slate-700 hover:bg-slate-100 dark:hover:bg-slate-800 text-xs font-semibold"
          >
            <FileSpreadsheet className="w-4 h-4 text-emerald-500" />
            Export CSV
          </a>
          <a
            href={analyticsService.getReportExportUrl('pdf')}
            className="inline-flex items-center gap-1.5 px-4 py-2 rounded-lg bg-indigo-600 hover:bg-indigo-700 text-white text-xs font-semibold"
          >
            <FileText className="w-4 h-4" />
            Download PDF
          </a>
        </div>
      </div>

      <ErrorMessage message={error} onRetry={loadReport} />

      {report && (
        <>
          <div className="grid grid-cols-1 sm:grid-cols-3 gap-4">
            <div className="card-surface p-4">
              <p className="text-xs text-slate-400">Total Experiments</p>
              <p className="text-2xl font-bold mt-1">{report.summary.total_experiments}</p>
            </div>
            <div className="card-surface p-4">
              <p className="text-xs text-slate-400">Total Runs Included</p>
              <p className="text-2xl font-bold mt-1">{report.summary.total_runs}</p>
            </div>
            <div className="card-surface p-4">
              <p className="text-xs text-slate-400">Registered Models</p>
              <p className="text-2xl font-bold mt-1">{report.summary.total_registered_models}</p>
            </div>
          </div>

          <div className="card-surface overflow-hidden">
            <div className="px-5 py-3.5 border-b border-slate-200 dark:border-slate-800 flex items-center justify-between">
              <h2 className="text-sm font-semibold">Model Evaluation Summary Table</h2>
              <span className="text-xs text-slate-400">
                Generated {formatDate(report.generated_at)}
              </span>
            </div>
            <div className="overflow-x-auto">
              <table className="w-full text-sm text-left">
                <thead className="bg-slate-50 dark:bg-slate-900/60 text-xs uppercase text-slate-500 border-b border-slate-200 dark:border-slate-800">
                  <tr>
                    <th className="px-4 py-3">Run ID</th>
                    <th className="px-4 py-3">Experiment</th>
                    <th className="px-4 py-3">Algorithm</th>
                    <th className="px-4 py-3">Task</th>
                    <th className="px-4 py-3">Primary Metric</th>
                    <th className="px-4 py-3">Time</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-slate-100 dark:divide-slate-800">
                  {(report.runs || []).map((r) => (
                    <tr key={r.run_id}>
                      <td className="px-4 py-2.5 font-mono text-xs">{r.run_id.slice(0, 10)}</td>
                      <td className="px-4 py-2.5 text-xs font-medium">{r.experiment_name}</td>
                      <td className="px-4 py-2.5 text-xs">{r.algorithm}</td>
                      <td className="px-4 py-2.5 capitalize text-xs">{r.task_type}</td>
                      <td className="px-4 py-2.5 font-mono text-xs text-emerald-500">
                        {r.primary_metric_name}: {formatMetric(r.primary_metric_value)}
                      </td>
                      <td className="px-4 py-2.5 font-mono text-xs">{r.execution_time}s</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>
        </>
      )}
    </div>
  )
}
