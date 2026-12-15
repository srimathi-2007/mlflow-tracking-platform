import {
  Activity,
  BarChart3,
  Boxes,
  ChevronLeft,
  ChevronRight,
  Database,
  FileBarChart2,
  FlaskConical,
  FolderArchive,
  GitCompare,
  LayoutDashboard,
  PlusCircle,
  Settings,
} from 'lucide-react'
import { NavLink } from 'react-router-dom'

const NAV_ITEMS = [
  { to: '/', label: 'Overview', icon: LayoutDashboard, end: true },
  { to: '/experiments', label: 'Experiments', icon: FlaskConical },
  { to: '/experiments/create', label: 'Run & Create', icon: PlusCircle },
  { to: '/compare', label: 'Model Comparison', icon: GitCompare },
  { to: '/models', label: 'Model Registry', icon: Boxes },
  { to: '/analytics', label: 'Analytics', icon: BarChart3 },
  { to: '/datasets', label: 'Datasets', icon: Database },
  { to: '/artifacts', label: 'Artifacts', icon: FolderArchive },
  { to: '/monitoring', label: 'Monitoring', icon: Activity },
  { to: '/reports', label: 'Reports', icon: FileBarChart2 },
  { to: '/settings', label: 'Settings', icon: Settings },
]

export default function Sidebar({ collapsed, setCollapsed }) {
  return (
    <aside
      className={`fixed inset-y-0 left-0 z-40 flex flex-col border-r border-slate-200 dark:border-slate-800 bg-white dark:bg-[#0f172a] transition-all duration-200 ${
        collapsed ? 'w-[72px]' : 'w-64'
      }`}
    >
      <div className="h-16 px-4 flex items-center justify-between border-b border-slate-200 dark:border-slate-800">
        <NavLink to="/" className="flex items-center gap-2.5 overflow-hidden">
          <img src="/logo.svg" alt="MLflow Platform" className="w-8 h-8 shrink-0" />
          {!collapsed && (
            <div className="truncate">
              <p className="text-sm font-bold tracking-tight text-slate-900 dark:text-white">
                MLflow Studio
              </p>
              <p className="text-[11px] text-slate-500 dark:text-slate-400">
                Experiment Platform
              </p>
            </div>
          )}
        </NavLink>
        <button
          onClick={() => setCollapsed(!collapsed)}
          className="hidden lg:flex p-1.5 rounded-md text-slate-400 hover:text-slate-700 dark:hover:text-slate-200 hover:bg-slate-100 dark:hover:bg-slate-800"
          aria-label="Collapse sidebar"
        >
          {collapsed ? <ChevronRight className="w-4 h-4" /> : <ChevronLeft className="w-4 h-4" />}
        </button>
      </div>

      <nav className="flex-1 overflow-y-auto py-4 px-2.5 space-y-1">
        {NAV_ITEMS.map(({ to, label, icon: Icon, end }) => (
          <NavLink
            key={to}
            to={to}
            end={end}
            title={collapsed ? label : undefined}
            className={({ isActive }) =>
              `flex items-center gap-3 px-3 py-2.5 rounded-lg text-sm font-medium transition-colors ${
                isActive
                  ? 'bg-indigo-600 text-white shadow-sm shadow-indigo-500/20'
                  : 'text-slate-600 dark:text-slate-400 hover:bg-slate-100 dark:hover:bg-slate-800/70 hover:text-slate-900 dark:hover:text-slate-100'
              }`
            }
          >
            <Icon className="w-4 h-4 shrink-0" />
            {!collapsed && <span className="truncate">{label}</span>}
          </NavLink>
        ))}
      </nav>

      {!collapsed && (
        <div className="p-3 m-3 rounded-xl bg-gradient-to-br from-indigo-500/10 to-cyan-500/10 border border-indigo-500/20">
          <p className="text-xs font-semibold text-indigo-600 dark:text-indigo-400">
            MLOps Tracking v1.0
          </p>
          <p className="text-[11px] text-slate-500 dark:text-slate-400 mt-0.5">
            FastAPI + MLflow + Scikit-learn
          </p>
        </div>
      )}
    </aside>
  )
}
