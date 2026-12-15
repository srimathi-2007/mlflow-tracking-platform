import { useEffect, useState } from 'react'
import { ArrowLeft } from 'lucide-react'
import { Link, useParams } from 'react-router-dom'
import ErrorMessage from '../components/common/ErrorMessage'
import Loading from '../components/common/Loading'
import ModelVersion from '../components/models/ModelVersion'
import { useToast } from '../hooks/useToast'
import { modelService } from '../services/modelService'
import { formatDate, formatMetric } from '../utils/formatters'

export default function ModelDetails() {
  const { name } = useParams()
  const decodedName = decodeURIComponent(name)
  const [model, setModel] = useState(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')
  const { addToast } = useToast()

  const loadModel = async () => {
    setLoading(true)
    setError('')
    try {
      const data = await modelService.getByName(decodedName)
      setModel(data)
    } catch (err) {
      setError(err.message)
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    loadModel()
  }, [decodedName])

  const handleStageChange = async (version, stage) => {
    try {
      const updated = await modelService.updateStage(decodedName, { version, stage })
      setModel(updated)
      addToast(`Moved v${version} to ${stage}`, 'success')
    } catch (err) {
      addToast(err.message, 'error')
    }
  }

  if (loading) return <Loading text="Loading registered model..." />
  if (error) return <ErrorMessage message={error} onRetry={loadModel} />
  if (!model) return null

  return (
    <div className="space-y-6">
      <div className="flex items-center gap-3">
        <Link
          to="/models"
          className="p-2 rounded-lg border border-slate-200 dark:border-slate-700 hover:bg-slate-100 dark:hover:bg-slate-800"
        >
          <ArrowLeft className="w-4 h-4" />
        </Link>
        <div>
          <h1 className="text-2xl font-bold tracking-tight">{model.name}</h1>
          <p className="text-sm text-slate-500 dark:text-slate-400">
            {model.description || 'MLflow Registered Model'}
          </p>
        </div>
      </div>

      <div className="grid grid-cols-1 sm:grid-cols-3 gap-4">
        <div className="card-surface p-4">
          <p className="text-xs text-slate-400">Latest Version</p>
          <p className="text-xl font-bold font-mono mt-1">v{model.latest_version}</p>
        </div>
        <div className="card-surface p-4">
          <p className="text-xs text-slate-400">Best Metric ({model.best_metric_name || 'score'})</p>
          <p className="text-xl font-bold font-mono text-emerald-500 mt-1">
            {formatMetric(model.best_metric_value)}
          </p>
        </div>
        <div className="card-surface p-4">
          <p className="text-xs text-slate-400">Last Updated</p>
          <p className="text-sm font-medium mt-1">{formatDate(model.updated_at)}</p>
        </div>
      </div>

      <ModelVersion versions={model.versions} onStageChange={handleStageChange} />
    </div>
  )
}
