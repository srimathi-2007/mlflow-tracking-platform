import { useEffect, useState } from 'react'
import { Database, Upload } from 'lucide-react'
import ErrorMessage from '../components/common/ErrorMessage'
import Loading from '../components/common/Loading'
import { useToast } from '../hooks/useToast'
import { modelService } from '../services/modelService'
import { formatBytes, formatDate } from '../utils/formatters'

export default function Datasets() {
  const [datasets, setDatasets] = useState([])
  const [selected, setSelected] = useState(null)
  const [loading, setLoading] = useState(true)
  const [uploading, setUploading] = useState(false)
  const [error, setError] = useState('')
  const { addToast } = useToast()

  const loadDatasets = async () => {
    setLoading(true)
    setError('')
    try {
      const res = await modelService.listDatasets()
      const list = res.datasets || []
      setDatasets(list)
      if (list.length > 0 && !selected) {
        setSelected(list[0])
      }
    } catch (err) {
      setError(err.message)
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    loadDatasets()
  }, [])

  const handleFileUpload = async (e) => {
    const file = e.target.files?.[0]
    if (!file) return
    const formData = new FormData()
    formData.append('file', file)
    formData.append('name', file.name.replace(/\.csv$/i, ''))
    setUploading(true)
    try {
      const uploaded = await modelService.uploadDataset(formData)
      addToast(`Uploaded dataset '${uploaded.name}'!`, 'success')
      setSelected(uploaded)
      loadDatasets()
    } catch (err) {
      addToast(err.message, 'error')
    } finally {
      setUploading(false)
      e.target.value = ''
    }
  }

  if (loading) return <Loading text="Loading dataset catalog..." />

  return (
    <div className="space-y-6">
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
        <div>
          <h1 className="text-2xl font-bold tracking-tight">Dataset Management</h1>
          <p className="text-sm text-slate-500 dark:text-slate-400">
            Upload CSV datasets, inspect schema, missing-value analysis, and preview rows
          </p>
        </div>

        <label className="inline-flex items-center gap-2 px-4 py-2 rounded-lg bg-indigo-600 hover:bg-indigo-700 text-white text-sm font-semibold cursor-pointer">
          <Upload className="w-4 h-4" />
          {uploading ? 'Uploading...' : 'Upload CSV Dataset'}
          <input type="file" accept=".csv" onChange={handleFileUpload} className="hidden" />
        </label>
      </div>

      <ErrorMessage message={error} onRetry={loadDatasets} />

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        <div className="card-surface p-4 space-y-2">
          <h2 className="text-xs font-semibold uppercase text-slate-500 px-2 pb-1">
            Dataset History ({datasets.length})
          </h2>
          {datasets.map((ds) => (
            <button
              key={ds.id}
              onClick={() => setSelected(ds)}
              className={`w-full text-left p-3 rounded-lg border transition-colors ${
                selected?.id === ds.id
                  ? 'border-indigo-500 bg-indigo-500/10'
                  : 'border-slate-200 dark:border-slate-800 hover:bg-slate-50 dark:hover:bg-slate-800/40'
              }`}
            >
              <div className="flex items-center gap-2">
                <Database className="w-4 h-4 text-indigo-500 shrink-0" />
                <p className="text-sm font-semibold truncate">{ds.name}</p>
              </div>
              <p className="text-xs text-slate-500 mt-1">
                {ds.num_rows} rows &bull; {ds.num_columns} cols &bull;{' '}
                {formatBytes(ds.file_size_bytes)}
              </p>
            </button>
          ))}
        </div>

        <div className="lg:col-span-2 space-y-6">
          {selected && (
            <>
              <div className="card-surface p-5 space-y-4">
                <div className="flex flex-wrap items-center justify-between gap-2">
                  <div>
                    <h2 className="text-lg font-bold">{selected.name}</h2>
                    <p className="text-xs text-slate-500">{selected.description}</p>
                  </div>
                  <span className="text-xs text-slate-400">
                    Uploaded {formatDate(selected.created_at)}
                  </span>
                </div>

                <div className="grid grid-cols-2 sm:grid-cols-4 gap-3 text-xs">
                  <div className="p-3 rounded-lg bg-slate-50 dark:bg-slate-900">
                    <p className="text-slate-400">Size</p>
                    <p className="font-bold text-sm mt-0.5">{formatBytes(selected.file_size_bytes)}</p>
                  </div>
                  <div className="p-3 rounded-lg bg-slate-50 dark:bg-slate-900">
                    <p className="text-slate-400">Rows</p>
                    <p className="font-bold text-sm mt-0.5">{selected.num_rows}</p>
                  </div>
                  <div className="p-3 rounded-lg bg-slate-50 dark:bg-slate-900">
                    <p className="text-slate-400">Columns</p>
                    <p className="font-bold text-sm mt-0.5">{selected.num_columns}</p>
                  </div>
                  <div className="p-3 rounded-lg bg-slate-50 dark:bg-slate-900">
                    <p className="text-slate-400">Missing Values</p>
                    <p className="font-bold text-sm mt-0.5 text-amber-500">
                      {selected.missing_values_count}
                    </p>
                  </div>
                </div>

                <div>
                  <h3 className="text-xs font-semibold uppercase text-slate-500 mb-2">
                    Missing Value &amp; Column Analysis
                  </h3>
                  <div className="flex flex-wrap gap-2">
                    {(selected.columns || []).map((col) => (
                      <span
                        key={col.name}
                        className="px-2.5 py-1 rounded-md border border-slate-200 dark:border-slate-800 text-xs font-mono"
                      >
                        {col.name} ({col.dtype}) &bull; missing:{' '}
                        {selected.missing_summary?.[col.name] ?? 0}
                      </span>
                    ))}
                  </div>
                </div>
              </div>

              <div className="card-surface overflow-hidden">
                <div className="px-5 py-3 border-b border-slate-200 dark:border-slate-800">
                  <h3 className="text-sm font-semibold">Dataset Preview (Top Rows)</h3>
                </div>
                <div className="overflow-x-auto">
                  <table className="w-full text-xs text-left">
                    <thead className="bg-slate-50 dark:bg-slate-900/60 border-b border-slate-200 dark:border-slate-800">
                      <tr>
                        {(selected.columns || []).map((c) => (
                          <th key={c.name} className="px-3 py-2.5 font-mono">
                            {c.name}
                          </th>
                        ))}
                      </tr>
                    </thead>
                    <tbody className="divide-y divide-slate-100 dark:divide-slate-800">
                      {(selected.preview || []).map((row, i) => (
                        <tr key={i}>
                          {(selected.columns || []).map((c) => (
                            <td key={c.name} className="px-3 py-2 font-mono whitespace-nowrap">
                              {String(row[c.name] ?? '')}
                            </td>
                          ))}
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              </div>
            </>
          )}
        </div>
      </div>
    </div>
  )
}
