import { useEffect, useState } from 'react'
import { Activity, CheckCircle2, RefreshCw, Server, XCircle } from 'lucide-react'
import ErrorMessage from '../components/common/ErrorMessage'
import Loading from '../components/common/Loading'
import StatCard from '../components/dashboard/StatCard'
import { analyticsService } from '../services/analyticsService'
import { formatDate, getStatusBadgeClass } from '../utils/formatters'

export default function Monitoring() {
  const [statusData, setStatusData] = useState(null)
  const [logsData, setLogsData] = useState(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')

  const loadMonitoring = async () => {
    setLoading(true)
    setError('')
    try {
      const [sRes, lRes] = await Promise.all([
        analyticsService.getMonitoringStatus(),
        analyticsService.getMonitoringLogs({ limit: 50 }),
      ])
      setStatusData(sRes)
      setLogsData(lRes)
    } catch (err) {
      setError(err.message)
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    loadMonitoring()
  }, [])

  if (loading) return <Loading text="Checking system & MLflow status..." />

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between gap-4">
        <div>
          <h1 className="text-2xl font-bold tracking-tight">System Monitoring</h1>
          <p className="text-sm text-slate-500 dark:text-slate-400">
            Live MLflow tracking server status, execution history, and system error logs
          </p>
        </div>
        <button
          onClick={loadMonitoring}
          className="inline-flex items-center gap-1.5 px-3.5 py-2 rounded-lg border border-slate-200 dark:border-slate-700 text-xs font-medium hover:bg-slate-100 dark:hover:bg-slate-800"
        >
          <RefreshCw className="w-3.5 h-3.5" />
          Refresh Status
        </button>
      </div>

      <ErrorMessage message={error} onRetry={loadMonitoring} />

      {statusData && (
        <>
          <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
            <StatCard
              title="MLflow Server"
              value={statusData.mlflow?.connected ? 'Online' : 'Fallback'}
              subtitle={statusData.mlflow?.tracking_uri}
              icon={Server}
              accent={statusData.mlflow?.connected ? 'emerald' : 'amber'}
            />
            <StatCard
              title="Running Runs"
              value={statusData.counts?.running ?? 0}
              subtitle="Currently executing"
              icon={Activity}
              accent="amber"
            />
            <StatCard
              title="Completed Runs"
              value={statusData.counts?.completed ?? 0}
              subtitle="Successful trainings"
              icon={CheckCircle2}
              accent="emerald"
            />
            <StatCard
              title="Failed Runs"
              value={statusData.counts?.failed ?? 0}
              subtitle="Recorded errors"
              icon={XCircle}
              accent="rose"
            />
          </div>

          <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
            <div className="card-surface overflow-hidden">
              <div className="px-5 py-3.5 border-b border-slate-200 dark:border-slate-800">
                <h2 className="text-sm font-semibold">Experiment Execution History</h2>
              </div>
              <div className="overflow-x-auto max-h-96">
                <table className="w-full text-xs text-left">
                  <thead className="bg-slate-50 dark:bg-slate-900/60 uppercase text-slate-500 border-b border-slate-200 dark:border-slate-800">
                    <tr>
                      <th className="px-4 py-2.5">Run</th>
                      <th className="px-4 py-2.5">Algorithm</th>
                      <th className="px-4 py-2.5">Status</th>
                      <th className="px-4 py-2.5">Time</th>
                    </tr>
                  </thead>
                  <tbody className="divide-y divide-slate-100 dark:divide-slate-800">
                    {(statusData.recent_runs || []).map((r) => (
                      <tr key={r.run_id}>
                        <td className="px-4 py-2.5 font-mono">{r.run_id.slice(0, 10)}</td>
                        <td className="px-4 py-2.5">{r.algorithm}</td>
                        <td className="px-4 py-2.5">
                          <span
                            className={`px-2 py-0.5 text-[10px] font-medium rounded-full border ${getStatusBadgeClass(
                              r.status
                            )}`}
                          >
                            {r.status}
                          </span>
                        </td>
                        <td className="px-4 py-2.5 font-mono">{r.execution_time}s</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </div>

            <div className="card-surface p-5 space-y-3">
              <h2 className="text-sm font-semibold">System &amp; Error Logs</h2>
              <div className="p-3 rounded-lg bg-slate-950 text-slate-200 font-mono text-xs max-h-80 overflow-y-auto space-y-1.5">
                {(logsData?.system_logs || []).length === 0 ? (
                  <p className="text-slate-500">No runtime log entries captured yet.</p>
                ) : (
                  logsData.system_logs.map((log, i) => (
                    <div key={i} className="leading-relaxed">
                      <span className="text-slate-500">[{log.level}]</span>{' '}
                      <span
                        className={
                          log.level === 'ERROR'
                            ? 'text-rose-400'
                            : log.level === 'WARNING'
                            ? 'text-amber-300'
                            : 'text-emerald-300'
                        }
                      >
                        {log.message}
                      </span>
                      <span className="text-slate-600 ml-2 text-[10px]">
                        ({formatDate(log.timestamp)})
                      </span>
                    </div>
                  ))
                )}
              </div>
            </div>
          </div>
        </>
      )}
    </div>
  )
}
