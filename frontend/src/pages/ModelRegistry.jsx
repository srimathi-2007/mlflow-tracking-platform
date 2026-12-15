import { useEffect, useState } from 'react'
import { LayoutGrid, List, Plus } from 'lucide-react'
import EmptyState from '../components/common/EmptyState'
import ErrorMessage from '../components/common/ErrorMessage'
import Loading from '../components/common/Loading'
import SearchBar from '../components/common/SearchBar'
import ModelCard from '../components/models/ModelCard'
import ModelTable from '../components/models/ModelTable'
import { useDebounce } from '../hooks/useDebounce'
import { useToast } from '../hooks/useToast'
import { experimentService } from '../services/experimentService'
import { modelService } from '../services/modelService'

export default function ModelRegistry() {
  const [models, setModels] = useState([])
  const [runs, setRuns] = useState([])
  const [search, setSearch] = useState('')
  const [viewMode, setViewMode] = useState('grid')
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')
  const [showModal, setShowModal] = useState(false)

  const [selectedRunId, setSelectedRunId] = useState('')
  const [modelName, setModelName] = useState('')
  const [stage, setStage] = useState('Staging')
  const [description, setDescription] = useState('')
  const [submitting, setSubmitting] = useState(false)

  const debouncedSearch = useDebounce(search, 250)
  const { addToast } = useToast()

  const loadModels = async () => {
    setLoading(true)
    setError('')
    try {
      const [modelsRes, runsRes] = await Promise.all([
        modelService.list({ search: debouncedSearch || undefined }),
        experimentService.listRuns({ limit: 50 }),
      ])
      setModels(modelsRes.models || [])
      const rList = runsRes.runs || []
      setRuns(rList)
      if (rList.length > 0 && !selectedRunId) {
        setSelectedRunId(rList[0].run_id)
      }
    } catch (err) {
      setError(err.message)
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    loadModels()
  }, [debouncedSearch])

  const handleRegister = async (e) => {
    e.preventDefault()
    if (!selectedRunId || !modelName.trim()) return
    setSubmitting(true)
    try {
      await modelService.register({
        run_id: selectedRunId,
        model_name: modelName.trim(),
        stage,
        description,
      })
      addToast(`Registered '${modelName}' to MLflow Model Registry!`, 'success')
      setShowModal(false)
      setModelName('')
      setDescription('')
      loadModels()
    } catch (err) {
      addToast(err.message, 'error')
    } finally {
      setSubmitting(false)
    }
  }

  return (
    <div className="space-y-6">
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
        <div>
          <h1 className="text-2xl font-bold tracking-tight">Model Registry</h1>
          <p className="text-sm text-slate-500 dark:text-slate-400">
            Versioned MLflow models with Staging, Production, and Archive lifecycle tracking
          </p>
        </div>
        <button
          onClick={() => setShowModal(true)}
          className="inline-flex items-center gap-2 px-4 py-2 rounded-lg bg-indigo-600 hover:bg-indigo-700 text-white text-sm font-semibold"
        >
          <Plus className="w-4 h-4" />
          Register Model
        </button>
      </div>

      <div className="flex items-center justify-between gap-3">
        <SearchBar
          value={search}
          onChange={setSearch}
          placeholder="Search registered models..."
        />
        <div className="flex items-center gap-1">
          <button
            onClick={() => setViewMode('grid')}
            className={`p-2 rounded-lg border ${
              viewMode === 'grid'
                ? 'bg-indigo-600 text-white border-indigo-600'
                : 'border-slate-200 dark:border-slate-700'
            }`}
          >
            <LayoutGrid className="w-4 h-4" />
          </button>
          <button
            onClick={() => setViewMode('table')}
            className={`p-2 rounded-lg border ${
              viewMode === 'table'
                ? 'bg-indigo-600 text-white border-indigo-600'
                : 'border-slate-200 dark:border-slate-700'
            }`}
          >
            <List className="w-4 h-4" />
          </button>
        </div>
      </div>

      <ErrorMessage message={error} onRetry={loadModels} />

      {loading ? (
        <Loading text="Loading registered models..." />
      ) : models.length === 0 ? (
        <EmptyState
          title="No registered models yet"
          description="Train an experiment run and register your best-performing model to MLflow Model Registry."
          action={
            <button
              onClick={() => setShowModal(true)}
              className="px-4 py-2 rounded-lg bg-indigo-600 text-white text-sm font-medium"
            >
              Register a Model
            </button>
          }
        />
      ) : viewMode === 'grid' ? (
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
          {models.map((m) => (
            <ModelCard key={m.id} model={m} />
          ))}
        </div>
      ) : (
        <ModelTable models={models} />
      )}

      {showModal && (
        <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/60 backdrop-blur-sm p-4">
          <div className="card-surface max-w-md w-full p-6 space-y-4">
            <h2 className="text-lg font-bold">Register Model to MLflow</h2>
            <form onSubmit={handleRegister} className="space-y-4 text-sm">
              <div>
                <label className="block text-xs font-medium mb-1">Source Experiment Run</label>
                <select
                  value={selectedRunId}
                  onChange={(e) => setSelectedRunId(e.target.value)}
                  required
                  className="w-full px-3 py-2 rounded-lg border border-slate-200 dark:border-slate-700 bg-white dark:bg-slate-900 text-xs"
                >
                  {runs.map((r) => (
                    <option key={r.run_id} value={r.run_id}>
                      {r.algorithm} ({r.run_id.slice(0, 8)}) - {r.primary_metric_name}:{' '}
                      {r.primary_metric_value}
                    </option>
                  ))}
                </select>
              </div>
              <div>
                <label className="block text-xs font-medium mb-1">Model Name</label>
                <input
                  type="text"
                  required
                  value={modelName}
                  onChange={(e) => setModelName(e.target.value)}
                  placeholder="e.g. Iris_Classifier_Prod"
                  className="w-full px-3 py-2 rounded-lg border border-slate-200 dark:border-slate-700 bg-white dark:bg-slate-900"
                />
              </div>
              <div>
                <label className="block text-xs font-medium mb-1">Target Stage</label>
                <select
                  value={stage}
                  onChange={(e) => setStage(e.target.value)}
                  className="w-full px-3 py-2 rounded-lg border border-slate-200 dark:border-slate-700 bg-white dark:bg-slate-900"
                >
                  <option value="Staging">Staging</option>
                  <option value="Production">Production</option>
                  <option value="None">None</option>
                </select>
              </div>
              <div>
                <label className="block text-xs font-medium mb-1">Description</label>
                <textarea
                  rows={2}
                  value={description}
                  onChange={(e) => setDescription(e.target.value)}
                  className="w-full px-3 py-2 rounded-lg border border-slate-200 dark:border-slate-700 bg-white dark:bg-slate-900"
                />
              </div>
              <div className="flex justify-end gap-2 pt-2">
                <button
                  type="button"
                  onClick={() => setShowModal(false)}
                  className="px-4 py-2 rounded-lg border border-slate-200 dark:border-slate-700 text-xs font-medium"
                >
                  Cancel
                </button>
                <button
                  type="submit"
                  disabled={submitting || runs.length === 0}
                  className="px-4 py-2 rounded-lg bg-indigo-600 hover:bg-indigo-700 text-white text-xs font-semibold disabled:opacity-50"
                >
                  {submitting ? 'Registering...' : 'Register'}
                </button>
              </div>
            </form>
          </div>
        </div>
      )}
    </div>
  )
}
