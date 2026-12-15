import { useEffect, useMemo, useState } from 'react'
import { LayoutGrid, List, Plus } from 'lucide-react'
import { Link } from 'react-router-dom'
import ConfirmDialog from '../components/common/ConfirmDialog'
import EmptyState from '../components/common/EmptyState'
import ErrorMessage from '../components/common/ErrorMessage'
import Loading from '../components/common/Loading'
import Pagination from '../components/common/Pagination'
import SearchBar from '../components/common/SearchBar'
import ExperimentCard from '../components/experiments/ExperimentCard'
import ExperimentTable from '../components/experiments/ExperimentTable'
import { useDebounce } from '../hooks/useDebounce'
import { useToast } from '../hooks/useToast'
import { experimentService } from '../services/experimentService'

export default function Experiments() {
  const [experiments, setExperiments] = useState([])
  const [search, setSearch] = useState('')
  const [taskFilter, setTaskFilter] = useState('all')
  const [viewMode, setViewMode] = useState('table')
  const [sortField, setSortField] = useState('updated_at')
  const [sortDir, setSortDir] = useState('desc')
  const [page, setPage] = useState(1)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')
  const [deleteTarget, setDeleteTarget] = useState(null)

  const debouncedSearch = useDebounce(search, 250)
  const { addToast } = useToast()
  const pageSize = 8

  const loadExperiments = async () => {
    setLoading(true)
    setError('')
    try {
      const res = await experimentService.list({
        search: debouncedSearch || undefined,
        task_type: taskFilter !== 'all' ? taskFilter : undefined,
      })
      setExperiments(res.experiments || [])
    } catch (err) {
      setError(err.message)
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    loadExperiments()
  }, [debouncedSearch, taskFilter])

  const sorted = useMemo(() => {
    const copy = [...experiments]
    copy.sort((a, b) => {
      const va = a[sortField] ?? ''
      const vb = b[sortField] ?? ''
      if (va < vb) return sortDir === 'asc' ? -1 : 1
      if (va > vb) return sortDir === 'asc' ? 1 : -1
      return 0
    })
    return copy
  }, [experiments, sortField, sortDir])

  const totalPages = Math.max(1, Math.ceil(sorted.length / pageSize))
  const paginated = sorted.slice((page - 1) * pageSize, page * pageSize)

  const handleSort = (field) => {
    if (sortField === field) {
      setSortDir((d) => (d === 'asc' ? 'desc' : 'asc'))
    } else {
      setSortField(field)
      setSortDir('asc')
    }
  }

  const confirmDelete = async () => {
    if (!deleteTarget) return
    try {
      await experimentService.remove(deleteTarget.id)
      addToast(`Deleted experiment '${deleteTarget.name}'`, 'success')
      setDeleteTarget(null)
      loadExperiments()
    } catch (err) {
      addToast(err.message, 'error')
    }
  }

  return (
    <div className="space-y-6">
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
        <div>
          <h1 className="text-2xl font-bold tracking-tight">Experiment Tracking</h1>
          <p className="text-sm text-slate-500 dark:text-slate-400">
            Browse, filter, and manage all MLflow-tracked experiments
          </p>
        </div>
        <Link
          to="/experiments/create"
          className="inline-flex items-center gap-2 px-4 py-2 rounded-lg bg-indigo-600 hover:bg-indigo-700 text-white text-sm font-semibold"
        >
          <Plus className="w-4 h-4" />
          New Experiment / Train
        </Link>
      </div>

      <div className="flex flex-col sm:flex-row items-stretch sm:items-center justify-between gap-3">
        <div className="flex flex-wrap items-center gap-3">
          <SearchBar
            value={search}
            onChange={(val) => {
              setSearch(val)
              setPage(1)
            }}
            placeholder="Search experiments..."
          />
          <select
            value={taskFilter}
            onChange={(e) => {
              setTaskFilter(e.target.value)
              setPage(1)
            }}
            className="px-3 py-2 text-sm rounded-lg border border-slate-200 dark:border-slate-700 bg-white dark:bg-slate-900"
          >
            <option value="all">All Tasks</option>
            <option value="classification">Classification</option>
            <option value="regression">Regression</option>
            <option value="clustering">Clustering</option>
          </select>
        </div>

        <div className="flex items-center gap-1 self-end">
          <button
            onClick={() => setViewMode('table')}
            className={`p-2 rounded-lg border ${
              viewMode === 'table'
                ? 'bg-indigo-600 text-white border-indigo-600'
                : 'border-slate-200 dark:border-slate-700'
            }`}
            title="Table view"
          >
            <List className="w-4 h-4" />
          </button>
          <button
            onClick={() => setViewMode('grid')}
            className={`p-2 rounded-lg border ${
              viewMode === 'grid'
                ? 'bg-indigo-600 text-white border-indigo-600'
                : 'border-slate-200 dark:border-slate-700'
            }`}
            title="Card view"
          >
            <LayoutGrid className="w-4 h-4" />
          </button>
        </div>
      </div>

      <ErrorMessage message={error} onRetry={loadExperiments} />

      {loading ? (
        <Loading text="Fetching experiments..." />
      ) : paginated.length === 0 ? (
        <EmptyState
          title="No experiments found"
          description="Create a new experiment or launch one of the 3 built-in ML pipelines."
          action={
            <Link
              to="/experiments/create"
              className="px-4 py-2 rounded-lg bg-indigo-600 text-white text-sm font-medium"
            >
              Create &amp; Run Experiment
            </Link>
          }
        />
      ) : (
        <>
          {viewMode === 'table' ? (
            <ExperimentTable
              experiments={paginated}
              sortField={sortField}
              sortDir={sortDir}
              onSort={handleSort}
              onDelete={setDeleteTarget}
            />
          ) : (
            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
              {paginated.map((exp) => (
                <ExperimentCard key={exp.id} experiment={exp} onDelete={setDeleteTarget} />
              ))}
            </div>
          )}
          <Pagination page={page} totalPages={totalPages} onPageChange={setPage} />
        </>
      )}

      <ConfirmDialog
        open={Boolean(deleteTarget)}
        title="Delete Experiment"
        message={`Are you sure you want to delete '${deleteTarget?.name}' and all its tracked runs?`}
        confirmLabel="Delete"
        onConfirm={confirmDelete}
        onCancel={() => setDeleteTarget(null)}
      />
    </div>
  )
}
