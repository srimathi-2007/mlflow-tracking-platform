import { useEffect, useState } from 'react'
import {
  Activity,
  Award,
  Boxes,
  FlaskConical,
  Play,
  RefreshCw,
  Zap,
} from 'lucide-react'
import { Link } from 'react-router-dom'
import ErrorMessage from '../components/common/ErrorMessage'
import Loading from '../components/common/Loading'
import ActivityFeed from '../components/dashboard/ActivityFeed'
import ExperimentChart from '../components/dashboard/ExperimentChart'
import MetricsChart from '../components/dashboard/MetricsChart'
import RecentExperiments from '../components/dashboard/RecentExperiments'
import StatCard from '../components/dashboard/StatCard'
import { analyticsService } from '../services/analyticsService'
import { experimentService } from '../services/experimentService'
import { formatMetric } from '../utils/formatters'

export default function Dashboard() {
  const [stats, setStats] = useState(null)
  const [experiments, setExperiments] = useState([])
  const [activities, setActivities] = useState([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')

  const loadData = async () => {
    setLoading(true)
    setError('')
    try {
      const [statsRes, expRes, actRes] = await Promise.all([
        analyticsService.getDashboardStats(),
        experimentService.list(),
        analyticsService.getRecentActivity(15),
      ])
      setStats(statsRes)
      setExperiments(expRes.experiments || [])
      setActivities(actRes.activities || [])
    } catch (err) {
      setError(err.message)
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    loadData()
  }, [])

  if (loading) return <Loading text="Loading MLflow platform overview..." />

  return (
    <div className="space-y-6">
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
        <div>
          <h1 className="text-2xl font-bold tracking-tight">Main Overview</h1>
          <p className="text-sm text-slate-500 dark:text-slate-400">
            Centralized MLflow experiment telemetry, model performance, and registry status
          </p>
        </div>
        <div className="flex items-center gap-2">
          <button
            onClick={loadData}
            className="inline-flex items-center gap-1.5 px-3 py-2 rounded-lg border border-slate-200 dark:border-slate-700 text-xs font-medium hover:bg-slate-100 dark:hover:bg-slate-800"
          >
            <RefreshCw className="w-3.5 h-3.5" />
            Refresh
          </button>
          <Link
            to="/experiments/create"
            className="inline-flex items-center gap-1.5 px-4 py-2 rounded-lg bg-indigo-600 hover:bg-indigo-700 text-white text-xs font-semibold shadow-sm"
          >
            <Play className="w-3.5 h-3.5" />
            Run ML Experiment
          </Link>
        </div>
      </div>

      <ErrorMessage message={error} onRetry={loadData} />

      {stats && (
        <>
          <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-5 gap-4">
            <StatCard
              title="Total Experiments"
              value={stats.total_experiments}
              subtitle={`${stats.active_experiments} active`}
              icon={FlaskConical}
              accent="indigo"
            />
            <StatCard
              title="Experiment Runs"
              value={stats.total_runs}
              subtitle={`${stats.completed_runs} finished`}
              icon={Activity}
              accent="cyan"
            />
            <StatCard
              title="Registered Models"
              value={stats.total_registered_models}
              subtitle="MLflow Registry"
              icon={Boxes}
              accent="emerald"
            />
            <StatCard
              title="Best Accuracy"
              value={stats.best_model_accuracy ? `${(stats.best_model_accuracy * 100).toFixed(2)}%` : '—'}
              subtitle={stats.best_model_summary?.algorithm || 'No classification runs'}
              icon={Award}
              accent="amber"
            />
            <StatCard
              title="Active Experiments"
              value={stats.active_experiments}
              subtitle={`${stats.total_datasets} datasets ready`}
              icon={Zap}
              accent="indigo"
            />
          </div>

          {stats.best_model_summary && (
            <div className="card-surface p-4 border-indigo-500/30 bg-gradient-to-r from-indigo-500/10 to-cyan-500/10 flex flex-col sm:flex-row sm:items-center justify-between gap-3">
              <div>
                <p className="text-xs font-semibold uppercase text-indigo-500">
                  Top Performing Model Identified
                </p>
                <p className="text-sm font-bold mt-0.5">
                  {stats.best_model_summary.algorithm} ({stats.best_model_summary.experiment_name})
                </p>
              </div>
              <div className="flex items-center gap-4">
                <span className="font-mono text-sm font-bold text-emerald-500">
                  Score:{' '}
                  {formatMetric(
                    stats.best_model_summary.accuracy ?? stats.best_model_summary.score
                  )}
                </span>
                <Link
                  to={`/runs/${stats.best_model_summary.run_id}`}
                  className="px-3 py-1.5 rounded-lg bg-indigo-600 text-white text-xs font-semibold hover:bg-indigo-700"
                >
                  Inspect Run
                </Link>
              </div>
            </div>
          )}

          <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
            <ExperimentChart data={stats.activity_series} />
            <MetricsChart data={stats.performance_overview} />
          </div>

          <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
            <RecentExperiments experiments={experiments} />
            <ActivityFeed activities={activities} />
          </div>
        </>
      )}
    </div>
  )
}
