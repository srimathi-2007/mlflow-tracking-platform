import { useEffect, useState } from 'react'
import { Download, FolderArchive } from 'lucide-react'
import { Link } from 'react-router-dom'
import EmptyState from '../components/common/EmptyState'
import ErrorMessage from '../components/common/ErrorMessage'
import Loading from '../components/common/Loading'
import { modelService } from '../services/modelService'
import { formatBytes, formatDate } from '../utils/formatters'

export default function Artifacts() {
  const [artifacts, setArtifacts] = useState([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')

  const loadArtifacts = async () => {
    setLoading(true)
    setError('')
    try {
      const res = await modelService.listArtifacts()
      setArtifacts(res.artifacts || [])
    } catch (err) {
      setError(err.message)
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    loadArtifacts()
  }, [])

  if (loading) return <Loading text="Loading MLflow artifacts..." />

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold tracking-tight">Artifact Management</h1>
        <p className="text-sm text-slate-500 dark:text-slate-400">
          Inspect generated model binaries, evaluation JSON artifacts, and download files
        </p>
      </div>

      <ErrorMessage message={error} onRetry={loadArtifacts} />

      {artifacts.length === 0 ? (
        <EmptyState
          title="No artifacts logged yet"
          description="Execute an experiment run to generate serialized joblib models and evaluation artifacts."
        />
      ) : (
        <div className="card-surface overflow-hidden">
          <div className="overflow-x-auto">
            <table className="w-full text-sm text-left">
              <thead className="bg-slate-50 dark:bg-slate-900/60 text-xs uppercase text-slate-500 border-b border-slate-200 dark:border-slate-800">
                <tr>
                  <th className="px-4 py-3">Artifact</th>
                  <th className="px-4 py-3">Type</th>
                  <th className="px-4 py-3">Algorithm / Run</th>
                  <th className="px-4 py-3">Size</th>
                  <th className="px-4 py-3">Storage URI</th>
                  <th className="px-4 py-3">Created</th>
                  <th className="px-4 py-3 text-right">Download</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-100 dark:divide-slate-800">
                {artifacts.map((a) => (
                  <tr key={a.id} className="hover:bg-slate-50/70 dark:hover:bg-slate-800/40">
                    <td className="px-4 py-3">
                      <div className="flex items-center gap-2">
                        <FolderArchive className="w-4 h-4 text-indigo-500 shrink-0" />
                        <span className="font-mono text-xs font-medium">{a.name}</span>
                      </div>
                    </td>
                    <td className="px-4 py-3 text-xs capitalize">{a.artifact_type}</td>
                    <td className="px-4 py-3 text-xs">
                      <p className="font-medium">{a.algorithm || '—'}</p>
                      <Link
                        to={`/runs/${a.mlflow_run_id}`}
                        className="font-mono text-[11px] text-indigo-500 hover:underline"
                      >
                        {a.mlflow_run_id.slice(0, 12)}
                      </Link>
                    </td>
                    <td className="px-4 py-3 font-mono text-xs">
                      {formatBytes(a.file_size_bytes)}
                    </td>
                    <td className="px-4 py-3 font-mono text-[11px] text-slate-400 max-w-xs truncate">
                      {a.storage_uri}
                    </td>
                    <td className="px-4 py-3 text-xs text-slate-500">
                      {formatDate(a.created_at)}
                    </td>
                    <td className="px-4 py-3 text-right">
                      <a
                        href={modelService.getArtifactDownloadUrl(a.id)}
                        className="inline-flex items-center gap-1 px-3 py-1.5 rounded-lg bg-indigo-600 hover:bg-indigo-700 text-white text-xs font-medium"
                      >
                        <Download className="w-3.5 h-3.5" />
                        Download
                      </a>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      )}
    </div>
  )
}
