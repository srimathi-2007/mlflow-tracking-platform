import { useEffect, useState } from 'react'
import { Award, GitCompare, Play, Trash2 } from 'lucide-react'
import { Link, useNavigate, useParams } from 'react-router-dom'
import ErrorMessage from '../components/common/ErrorMessage'
import Loading from '../components/common/Loading'
import { useToast } from '../hooks/useToast'
import { experimentService } from '../services/experimentService'
import { modelService } from '../services/modelService'
import { formatDate, formatMetric, getStatusBadgeClass } from '../utils/formatters'

export default function ExperimentDetails() {
  const { id } = useParams()
  const navigate = useNavigate()
  const { addToast } = useToast()
  const [experiment, setExperiment] = useState(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')
  const [selectedRunIds, setSelectedRunIds] = useState([])
  const [registering, setRegistering] = useState(false)

  const loadDetails = async () => {
    setLoading(true)
    setError('')
    try {
      const res = await experimentService.getById(id)
      setExperiment(res)
    } catch (err) {
      setError(err.message)
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    loadDetails()
  }, [id])

  const toggleRun = (runId) => {
    setSelectedRunIds((prev) =>
      prev.includes(runId) ? prev.filter((r) => r !== runId) : [...prev, runId]
    )
  }

  const handleRegisterBest = async () => {
    if (!experiment?.best_run) return
    setRegistering(true)
    try {
      const modelName = `${experiment.name}_Best_Model`
      await modelService.register({
        run_id: experiment.best_run.run_id,
        model_name: modelName,
        stage: 'Production',
        description: `Best ${experiment.best_run.algorithm} model from ${experiment.name}`,
      })
      addToast(`Registered '${modelName}' to MLflow Model Registry!`, 'success')
      navigate(`/models/${encodeURIComponent(modelName)}`)
    } catch (err) {
      addToast(err.message, 'error')
    } finally {
      setRegistering(false)
    }
  }

  const handleTriggerRun = async () => {
    try {
      if (experiment.task_type === 'regression') {
        await experimentService.trainRegression({
          experiment_id: experiment.id,
          experiment_name: experiment.name,
        })
      } else if (experiment.task_type === 'clustering') {
        await experimentService.trainClustering({
          experiment_id: experiment.id,
          experiment_name: experiment.name,
        })
      } else {
        await experimentService.trainClassification({
          experiment_id: experiment.id,
          experiment_name: experiment.name,
        })
      }
      addToast('New MLflow training runs completed!', 'success')
      loadDetails()
    } catch (err) {
      addToast(err.message, 'error')
    }
  }

  const handleDelete = async () => {
    try {
      await experimentService.remove(experiment.id)
      addToast('Experiment deleted', 'success')
      navigate('/experiments')
    } catch (err) {
      addToast(err.message, 'error')
    }
  }

  if (loading) return <Loading text="Loading experiment runs..." />
  if (error) return <ErrorMessage message={error} onRetry={loadDetails} />
  if (!experiment) return null

  return (
    <div className="space-y-6">
      <div className="flex flex-col md:flex-row md:items-center justify-between gap-4">
        <div>
          <div className="flex items-center gap-2">
            <h1 className="text-2xl font-bold tracking-tight">{experiment.name}</h1>
            <span
              className={`px-2.5 py-0.5 text-xs font-medium rounded-full border ${getStatusBadgeClass(
                experiment.status
              )}`}
            >
              {experiment.status}
            </span>
          </div>
          <p className="text-sm text-slate-500 dark:text-slate-400 mt-1">
            {experiment.description || 'MLflow Experiment'} &bull; Task: {experiment.task_type} &bull;
            MLflow ID: <span className="font-mono">{experiment.mlflow_experiment_id || '—'}</span>
          </p>
        </div>

        <div className="flex flex-wrap items-center gap-2">
          <button
            onClick={handleTriggerRun}
            className="inline-flex items-center gap-1.5 px-3.5 py-2 rounded-lg bg-indigo-600 hover:bg-indigo-700 text-white text-xs font-semibold"
          >
            <Play className="w-3.5 h-3.5" />
            Run Models
          </button>
          {selectedRunIds.length >= 2 && (
            <Link
              to={`/compare?runs=${selectedRunIds.join(',')}`}
              className="inline-flex items-center gap-1.5 px-3.5 py-2 rounded-lg bg-cyan-600 hover:bg-cyan-700 text-white text-xs font-semibold"
            >
              <GitCompare className="w-3.5 h-3.5" />
              Compare ({selectedRunIds.length})
            </Link>
          )}
          <button
            onClick={handleDelete}
            className="inline-flex items-center gap-1.5 px-3 py-2 rounded-lg border border-rose-500/30 text-rose-500 hover:bg-rose-500/10 text-xs font-semibold"
          >
            <Trash2 className="w-3.5 h-3.5" />
            Delete
          </button>
        </div>
      </div>

      {experiment.best_run && (
        <div className="card-surface p-5 border-emerald-500/30 bg-emerald-500/5 flex flex-col sm:flex-row sm:items-center justify-between gap-4">
          <div className="flex items-center gap-3">
            <div className="p-2.5 rounded-xl bg-emerald-500/20 text-emerald-500">
              <Award className="w-5 h-5" />
            </div>
            <div>
              <p className="text-xs font-semibold uppercase text-emerald-500">
                Best Performing Model
              </p>
              <p className="text-sm font-bold">
                {experiment.best_run.algorithm} &bull;{' '}
                {experiment.best_run.primary_metric_name}:{' '}
                {formatMetric(experiment.best_run.primary_metric_value)}
              </p>
            </div>
          </div>
          <button
            onClick={handleRegisterBest}
            disabled={registering}
            className="px-4 py-2 rounded-lg bg-emerald-600 hover:bg-emerald-700 text-white text-xs font-semibold disabled:opacity-50"
          >
            {registering ? 'Registering...' : 'Register Best Model'}
          </button>
        </div>
      )}

      <div className="card-surface overflow-hidden">
        <div className="px-5 py-3.5 border-b border-slate-200 dark:border-slate-800 flex items-center justify-between">
          <h2 className="text-sm font-semibold">Experiment Runs ({experiment.runs?.length || 0})</h2>
          <span className="text-xs text-slate-400">Select 2+ runs to compare</span>
        </div>
        <div className="overflow-x-auto">
          <table className="w-full text-sm text-left">
            <thead className="bg-slate-50 dark:bg-slate-900/60 text-xs uppercase text-slate-500 border-b border-slate-200 dark:border-slate-800">
              <tr>
                <th className="px-4 py-3 w-10">Pick</th>
                <th className="px-4 py-3">Run Name / ID</th>
                <th className="px-4 py-3">Algorithm</th>
                <th className="px-4 py-3">Primary Metric</th>
                <th className="px-4 py-3">Time</th>
                <th className="px-4 py-3">Status</th>
                <th className="px-4 py-3">Started</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-100 dark:divide-slate-800">
              {(experiment.runs || []).map((r) => (
                <tr key={r.run_id} className="hover:bg-slate-50/70 dark:hover:bg-slate-800/40">
                  <td className="px-4 py-3">
                    <input
                      type="checkbox"
                      checked={selectedRunIds.includes(r.run_id)}
                      onChange={() => toggleRun(r.run_id)}
                    />
                  </td>
                  <td className="px-4 py-3">
                    <Link
                      to={`/runs/${r.run_id}`}
                      className="font-medium text-indigo-500 hover:underline block"
                    >
                      {r.run_name}
                    </Link>
                    <span className="font-mono text-[11px] text-slate-400">{r.run_id}</span>
                  </td>
                  <td className="px-4 py-3">{r.algorithm}</td>
                  <td className="px-4 py-3 font-mono text-xs text-emerald-500">
                    {r.primary_metric_name}: {formatMetric(r.primary_metric_value)}
                  </td>
                  <td className="px-4 py-3 font-mono text-xs">{r.execution_time}s</td>
                  <td className="px-4 py-3">
                    <span
                      className={`px-2 py-0.5 text-[11px] font-medium rounded-full border ${getStatusBadgeClass(
                        r.status
                      )}`}
                    >
                      {r.status}
                    </span>
                  </td>
                  <td className="px-4 py-3 text-xs text-slate-500">{formatDate(r.started_at)}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  )
}
