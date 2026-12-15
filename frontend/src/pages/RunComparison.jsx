import { useEffect, useState } from 'react'
import { GitCompare } from 'lucide-react'
import { useSearchParams } from 'react-router-dom'
import {
  Bar,
  BarChart,
  CartesianGrid,
  Legend,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from 'recharts'
import EmptyState from '../components/common/EmptyState'
import ErrorMessage from '../components/common/ErrorMessage'
import Loading from '../components/common/Loading'
import RunComparisonPanel from '../components/experiments/RunComparison'
import { useToast } from '../hooks/useToast'
import { experimentService } from '../services/experimentService'
import { formatMetric } from '../utils/formatters'

export default function RunComparison() {
  const [searchParams] = useSearchParams()
  const [allRuns, setAllRuns] = useState([])
  const [selectedIds, setSelectedIds] = useState([])
  const [comparison, setComparison] = useState(null)
  const [loading, setLoading] = useState(true)
  const [comparing, setComparing] = useState(false)
  const [error, setError] = useState('')
  const { addToast } = useToast()

  useEffect(() => {
    const loadRuns = async () => {
      setLoading(true)
      try {
        const res = await experimentService.listRuns({ limit: 100 })
        const runs = res.runs || []
        setAllRuns(runs)

        const preselected = searchParams.get('runs')
        const initialIds = preselected
          ? preselected.split(',').filter(Boolean)
          : runs.slice(0, Math.min(3, runs.length)).map((r) => r.run_id)

        setSelectedIds(initialIds)
        if (initialIds.length >= 2) {
          const cmp = await experimentService.compareRuns(initialIds)
          setComparison(cmp)
        }
      } catch (err) {
        setError(err.message)
      } finally {
        setLoading(false)
      }
    }
    loadRuns()
  }, [])

  const toggleSelect = (runId) => {
    setSelectedIds((prev) =>
      prev.includes(runId) ? prev.filter((id) => id !== runId) : [...prev, runId]
    )
  }

  const handleCompare = async () => {
    if (selectedIds.length < 2) {
      addToast('Select at least 2 runs to compare.', 'error')
      return
    }
    setComparing(true)
    try {
      const cmp = await experimentService.compareRuns(selectedIds)
      setComparison(cmp)
    } catch (err) {
      addToast(err.message, 'error')
    } finally {
      setComparing(false)
    }
  }

  const chartData = (comparison?.runs || []).map((r) => ({
    name: `${r.algorithm} (${r.run_id.slice(0, 5)})`,
    primary: Number(r.primary_metric_value || 0),
    precision: Number(r.metrics?.precision || 0),
    recall: Number(r.metrics?.recall || 0),
    f1_score: Number(r.metrics?.f1_score || 0),
    execution_time: Number(r.execution_time || 0),
  }))

  if (loading) return <Loading text="Loading experiment runs..." />

  return (
    <div className="space-y-6">
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
        <div>
          <h1 className="text-2xl font-bold tracking-tight">Model Comparison</h1>
          <p className="text-sm text-slate-500 dark:text-slate-400">
            Select runs to compare accuracy, precision, recall, F1-score, execution time, and parameters
          </p>
        </div>
        <button
          onClick={handleCompare}
          disabled={comparing || selectedIds.length < 2}
          className="inline-flex items-center gap-2 px-4 py-2 rounded-lg bg-indigo-600 hover:bg-indigo-700 disabled:opacity-50 text-white text-sm font-semibold"
        >
          <GitCompare className="w-4 h-4" />
          {comparing ? 'Comparing...' : `Compare Selected (${selectedIds.length})`}
        </button>
      </div>

      <ErrorMessage message={error} />

      {allRuns.length < 2 ? (
        <EmptyState
          title="Need at least 2 runs to compare"
          description="Execute the Classification or Regression experiments first to generate multiple MLflow runs."
        />
      ) : (
        <>
          <div className="card-surface p-4">
            <h2 className="text-xs font-semibold uppercase text-slate-500 mb-3">
              Select Runs for Comparison
            </h2>
            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-2.5 max-h-56 overflow-y-auto">
              {allRuns.map((r) => (
                <label
                  key={r.run_id}
                  className={`flex items-center justify-between p-2.5 rounded-lg border cursor-pointer text-xs transition-colors ${
                    selectedIds.includes(r.run_id)
                      ? 'border-indigo-500 bg-indigo-500/10'
                      : 'border-slate-200 dark:border-slate-800'
                  }`}
                >
                  <div className="flex items-center gap-2 min-w-0">
                    <input
                      type="checkbox"
                      checked={selectedIds.includes(r.run_id)}
                      onChange={() => toggleSelect(r.run_id)}
                    />
                    <div className="min-w-0">
                      <p className="font-semibold truncate">{r.algorithm}</p>
                      <p className="font-mono text-[11px] text-slate-400">{r.run_id.slice(0, 10)}</p>
                    </div>
                  </div>
                  <span className="font-mono text-emerald-500 shrink-0">
                    {formatMetric(r.primary_metric_value)}
                  </span>
                </label>
              ))}
            </div>
          </div>

          {comparison && (
            <>
              <div className="card-surface p-5">
                <h3 className="text-sm font-semibold mb-4">Performance Comparison Chart</h3>
                <div className="h-72">
                  <ResponsiveContainer width="100%" height="100%">
                    <BarChart data={chartData}>
                      <CartesianGrid strokeDasharray="3 3" stroke="#334155" opacity={0.25} />
                      <XAxis dataKey="name" tick={{ fontSize: 11, fill: '#94a3b8' }} />
                      <YAxis tick={{ fontSize: 11, fill: '#94a3b8' }} />
                      <Tooltip
                        contentStyle={{
                          backgroundColor: '#0f172a',
                          border: '1px solid #334155',
                          borderRadius: '8px',
                          fontSize: '12px',
                          color: '#f8fafc',
                        }}
                      />
                      <Legend wrapperStyle={{ fontSize: '12px' }} />
                      <Bar dataKey="primary" name="Primary Score" fill="#6366f1" radius={[4, 4, 0, 0]} />
                      <Bar dataKey="precision" name="Precision" fill="#06b6d4" radius={[4, 4, 0, 0]} />
                      <Bar dataKey="recall" name="Recall" fill="#10b981" radius={[4, 4, 0, 0]} />
                      <Bar dataKey="f1_score" name="F1-Score" fill="#f59e0b" radius={[4, 4, 0, 0]} />
                    </BarChart>
                  </ResponsiveContainer>
                </div>
              </div>

              <RunComparisonPanel comparison={comparison} />
            </>
          )}
        </>
      )}
    </div>
  )
}
