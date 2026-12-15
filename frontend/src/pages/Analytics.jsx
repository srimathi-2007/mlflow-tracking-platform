import { useEffect, useState } from 'react'
import {
  Bar,
  BarChart,
  CartesianGrid,
  Cell,
  Pie,
  PieChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from 'recharts'
import AccuracyChart from '../components/analytics/AccuracyChart'
import LossChart from '../components/analytics/LossChart'
import PerformanceChart from '../components/analytics/PerformanceChart'
import ErrorMessage from '../components/common/ErrorMessage'
import Loading from '../components/common/Loading'
import { analyticsService } from '../services/analyticsService'
import { formatMetric } from '../utils/formatters'

const PIE_COLORS = ['#6366f1', '#06b6d4', '#10b981', '#f59e0b']

export default function Analytics() {
  const [metricsData, setMetricsData] = useState(null)
  const [perfData, setPerfData] = useState(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')

  const loadAnalytics = async () => {
    setLoading(true)
    setError('')
    try {
      const [mRes, pRes] = await Promise.all([
        analyticsService.getAnalyticsMetrics(),
        analyticsService.getPerformanceLeaderboard(),
      ])
      setMetricsData(mRes)
      setPerfData(pRes)
    } catch (err) {
      setError(err.message)
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    loadAnalytics()
  }, [])

  if (loading) return <Loading text="Computing MLflow analytics..." />
  if (error) return <ErrorMessage message={error} onRetry={loadAnalytics} />

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold tracking-tight">Analytics &amp; Telemetry</h1>
        <p className="text-sm text-slate-500 dark:text-slate-400">
          Accuracy trajectories, precision/recall/F1 comparisons, training latencies, and leaderboard
        </p>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <AccuracyChart data={metricsData?.accuracy_trends || []} />
        <PerformanceChart data={metricsData?.precision_recall_f1 || []} />
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <LossChart data={metricsData?.training_durations || []} />

        <div className="card-surface p-5">
          <h3 className="text-sm font-semibold mb-1">Task Distribution &amp; Timeline</h3>
          <p className="text-xs text-slate-500 dark:text-slate-400 mb-4">
            Run distribution across Classification, Regression, and Clustering
          </p>
          <div className="grid grid-cols-1 sm:grid-cols-2 gap-4 h-64">
            <ResponsiveContainer width="100%" height="100%">
              <PieChart>
                <Pie
                  data={perfData?.task_distribution || []}
                  dataKey="count"
                  nameKey="task_type"
                  cx="50%"
                  cy="50%"
                  outerRadius={70}
                  label
                >
                  {(perfData?.task_distribution || []).map((_, idx) => (
                    <Cell key={idx} fill={PIE_COLORS[idx % PIE_COLORS.length]} />
                  ))}
                </Pie>
                <Tooltip />
              </PieChart>
            </ResponsiveContainer>

            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={metricsData?.activity_timeline || []}>
                <CartesianGrid strokeDasharray="3 3" stroke="#334155" opacity={0.25} />
                <XAxis dataKey="date" tick={{ fontSize: 10, fill: '#94a3b8' }} />
                <YAxis allowDecimals={false} tick={{ fontSize: 10, fill: '#94a3b8' }} />
                <Tooltip />
                <Bar dataKey="runs" name="Daily Runs" fill="#6366f1" radius={[4, 4, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>
      </div>

      {/* Model Performance Leaderboard */}
      <div className="card-surface overflow-hidden">
        <div className="px-5 py-3.5 border-b border-slate-200 dark:border-slate-800">
          <h3 className="text-sm font-semibold">Model Performance Leaderboard</h3>
        </div>
        <div className="overflow-x-auto">
          <table className="w-full text-sm text-left">
            <thead className="bg-slate-50 dark:bg-slate-900/60 text-xs uppercase text-slate-500 border-b border-slate-200 dark:border-slate-800">
              <tr>
                <th className="px-4 py-3">Rank</th>
                <th className="px-4 py-3">Algorithm</th>
                <th className="px-4 py-3">Experiment</th>
                <th className="px-4 py-3">Task</th>
                <th className="px-4 py-3">Primary Metric</th>
                <th className="px-4 py-3">Time (s)</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-100 dark:divide-slate-800">
              {(perfData?.leaderboard || []).slice(0, 15).map((row, idx) => (
                <tr key={row.run_id}>
                  <td className="px-4 py-2.5 font-mono font-bold">#{idx + 1}</td>
                  <td className="px-4 py-2.5 font-medium">{row.algorithm}</td>
                  <td className="px-4 py-2.5 text-xs text-slate-500">{row.experiment_name}</td>
                  <td className="px-4 py-2.5 capitalize text-xs">{row.task_type}</td>
                  <td className="px-4 py-2.5 font-mono text-xs text-emerald-500">
                    {row.primary_metric_name}: {formatMetric(row.primary_metric_value)}
                  </td>
                  <td className="px-4 py-2.5 font-mono text-xs">{row.execution_time}s</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  )
}
