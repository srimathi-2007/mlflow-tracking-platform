import { useEffect, useState } from 'react'
import { Boxes, Download } from 'lucide-react'
import { useNavigate, useParams } from 'react-router-dom'
import ErrorMessage from '../components/common/ErrorMessage'
import Loading from '../components/common/Loading'
import RunDetailsPanel from '../components/experiments/RunDetails'
import { useToast } from '../hooks/useToast'
import { experimentService } from '../services/experimentService'
import { modelService } from '../services/modelService'
import { formatBytes } from '../utils/formatters'

export default function RunDetailsPage() {
  const { runId } = useParams()
  const navigate = useNavigate()
  const { addToast } = useToast()
  const [run, setRun] = useState(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')
  const [modelName, setModelName] = useState('')
  const [registering, setRegistering] = useState(false)

  const loadRun = async () => {
    setLoading(true)
    setError('')
    try {
      const data = await experimentService.getRun(runId)
      setRun(data)
      setModelName(`${data.algorithm.replace(/\s+/g, '_')}_Model`)
    } catch (err) {
      setError(err.message)
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    loadRun()
  }, [runId])

  const handleRegister = async (e) => {
    e.preventDefault()
    if (!modelName.trim()) return
    setRegistering(true)
    try {
      await modelService.register({
        run_id: run.run_id,
        model_name: modelName.trim(),
        stage: 'Staging',
        description: `Registered from run ${run.run_id} (${run.algorithm})`,
      })
      addToast(`Model '${modelName}' registered in MLflow!`, 'success')
      navigate(`/models/${encodeURIComponent(modelName.trim())}`)
    } catch (err) {
      addToast(err.message, 'error')
    } finally {
      setRegistering(false)
    }
  }

  if (loading) return <Loading text="Loading MLflow run details..." />
  if (error) return <ErrorMessage message={error} onRetry={loadRun} />
  if (!run) return null

  return (
    <div className="space-y-6">
      <div className="flex flex-col md:flex-row md:items-center justify-between gap-4">
        <div>
          <h1 className="text-2xl font-bold tracking-tight">{run.run_name}</h1>
          <p className="text-sm text-slate-500 dark:text-slate-400">
            Experiment: {run.experiment_name || run.experiment_id}
          </p>
        </div>

        <form onSubmit={handleRegister} className="flex items-center gap-2">
          <input
            type="text"
            value={modelName}
            onChange={(e) => setModelName(e.target.value)}
            placeholder="Registry model name"
            className="px-3 py-2 text-xs rounded-lg border border-slate-200 dark:border-slate-700 bg-white dark:bg-slate-900"
          />
          <button
            type="submit"
            disabled={registering}
            className="inline-flex items-center gap-1.5 px-3.5 py-2 rounded-lg bg-indigo-600 hover:bg-indigo-700 text-white text-xs font-semibold"
          >
            <Boxes className="w-3.5 h-3.5" />
            {registering ? 'Registering...' : 'Register Model'}
          </button>
        </form>
      </div>

      <RunDetailsPanel run={run} />

      <div className="card-surface p-5">
        <h3 className="text-sm font-semibold mb-3">
          Run Artifacts ({run.artifacts?.length || 0})
        </h3>
        {!run.artifacts?.length ? (
          <p className="text-xs text-slate-400">No artifact files recorded for this run.</p>
        ) : (
          <div className="divide-y divide-slate-100 dark:divide-slate-800">
            {run.artifacts.map((a) => (
              <div key={a.id} className="py-2.5 flex items-center justify-between text-xs">
                <div>
                  <p className="font-mono font-medium">{a.name}</p>
                  <p className="text-slate-400">
                    {a.artifact_type} &bull; {formatBytes(a.file_size_bytes)}
                  </p>
                </div>
                <a
                  href={modelService.getArtifactDownloadUrl(a.id)}
                  className="inline-flex items-center gap-1 px-3 py-1.5 rounded-lg border border-slate-200 dark:border-slate-700 hover:bg-slate-100 dark:hover:bg-slate-800 font-medium"
                >
                  <Download className="w-3.5 h-3.5" />
                  Download
                </a>
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  )
}
