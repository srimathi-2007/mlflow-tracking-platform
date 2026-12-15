import { useEffect, useState } from 'react'
import { CheckCircle2, Moon, Sun, WifiOff } from 'lucide-react'
import { useAuth } from '../hooks/useAuth'
import { useTheme } from '../hooks/useTheme'
import { useToast } from '../hooks/useToast'
import { analyticsService } from '../services/analyticsService'
import { API_BASE_URL, MLFLOW_UI_URL } from '../utils/constants'

export default function Settings() {
  const { theme, setTheme } = useTheme()
  const { user } = useAuth()
  const { addToast } = useToast()
  const [status, setStatus] = useState(null)

  useEffect(() => {
    analyticsService
      .getMonitoringStatus()
      .then(setStatus)
      .catch(() => setStatus(null))
  }, [])

  const applyTheme = (mode) => {
    setTheme(mode)
    addToast(`Theme switched to ${mode} mode`, 'success')
  }

  return (
    <div className="space-y-6 max-w-3xl">
      <div>
        <h1 className="text-2xl font-bold tracking-tight">Platform Settings</h1>
        <p className="text-sm text-slate-500 dark:text-slate-400">
          Configure appearance, MLflow tracking server connectivity, and API preferences
        </p>
      </div>

      <div className="card-surface p-6 space-y-4">
        <h2 className="text-base font-semibold">Theme Preferences</h2>
        <div className="grid grid-cols-2 gap-4">
          <button
            onClick={() => applyTheme('dark')}
            className={`p-4 rounded-xl border flex items-center gap-3 transition-colors ${
              theme === 'dark'
                ? 'border-indigo-500 bg-indigo-500/10'
                : 'border-slate-200 dark:border-slate-800'
            }`}
          >
            <Moon className="w-5 h-5 text-indigo-400" />
            <div className="text-left">
              <p className="text-sm font-semibold">Dark Mode</p>
              <p className="text-xs text-slate-400">Default MLOps studio theme</p>
            </div>
          </button>

          <button
            onClick={() => applyTheme('light')}
            className={`p-4 rounded-xl border flex items-center gap-3 transition-colors ${
              theme === 'light'
                ? 'border-indigo-500 bg-indigo-500/10'
                : 'border-slate-200 dark:border-slate-800'
            }`}
          >
            <Sun className="w-5 h-5 text-amber-500" />
            <div className="text-left">
              <p className="text-sm font-semibold">Light Mode</p>
              <p className="text-xs text-slate-400">High-contrast daylight UI</p>
            </div>
          </button>
        </div>
      </div>

      <div className="card-surface p-6 space-y-4">
        <h2 className="text-base font-semibold">MLflow &amp; Backend Connection Status</h2>
        <div className="space-y-3 text-sm">
          <div className="flex items-center justify-between p-3 rounded-lg bg-slate-50 dark:bg-slate-900">
            <div>
              <p className="font-medium">FastAPI Backend API</p>
              <p className="font-mono text-xs text-slate-400">{API_BASE_URL}</p>
            </div>
            {status?.api_status === 'healthy' ? (
              <span className="inline-flex items-center gap-1 text-xs font-semibold text-emerald-500">
                <CheckCircle2 className="w-4 h-4" /> Connected
              </span>
            ) : (
              <span className="inline-flex items-center gap-1 text-xs font-semibold text-rose-500">
                <WifiOff className="w-4 h-4" /> Unreachable
              </span>
            )}
          </div>

          <div className="flex items-center justify-between p-3 rounded-lg bg-slate-50 dark:bg-slate-900">
            <div>
              <p className="font-medium">MLflow Tracking Server</p>
              <p className="font-mono text-xs text-slate-400">
                {status?.mlflow?.tracking_uri || MLFLOW_UI_URL}
              </p>
            </div>
            <span
              className={`text-xs font-semibold ${
                status?.mlflow?.connected ? 'text-emerald-500' : 'text-amber-500'
              }`}
            >
              {status?.mlflow?.connected ? 'Tracking Server Online' : 'Local Store Fallback'}
            </span>
          </div>

          <div className="flex items-center justify-between p-3 rounded-lg bg-slate-50 dark:bg-slate-900">
            <div>
              <p className="font-medium">Database Engine</p>
              <p className="font-mono text-xs text-slate-400">
                {status?.database_backend || 'sqlite'} (SQLAlchemy ORM)
              </p>
            </div>
            <span className="text-xs font-semibold text-emerald-500">Ready</span>
          </div>
        </div>
      </div>

      <div className="card-surface p-6 space-y-2 text-sm">
        <h2 className="text-base font-semibold">Active User Session</h2>
        <p className="text-slate-500 dark:text-slate-400 text-xs">
          {user ? `${user.full_name} (${user.email}) — ${user.role}` : 'Browsing in guest workspace mode'}
        </p>
      </div>
    </div>
  )
}
