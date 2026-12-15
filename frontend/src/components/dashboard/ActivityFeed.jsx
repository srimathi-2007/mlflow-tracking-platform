import { CheckCircle2, XCircle } from 'lucide-react'
import { formatDate } from '../../utils/formatters'

export default function ActivityFeed({ activities = [] }) {
  return (
    <div className="card-surface p-5">
      <div className="mb-4">
        <h3 className="text-sm font-semibold">Recent Activity Feed</h3>
        <p className="text-xs text-slate-500 dark:text-slate-400">
          Live MLflow runs, registrations &amp; dataset events
        </p>
      </div>

      {activities.length === 0 ? (
        <p className="text-xs text-slate-400 py-6 text-center">No recent activity yet.</p>
      ) : (
        <div className="space-y-3 max-h-80 overflow-y-auto pr-1">
          {activities.map((item) => (
            <div key={item.id} className="flex items-start gap-3 text-sm">
              {item.status === 'failed' ? (
                <XCircle className="w-4 h-4 text-rose-500 mt-0.5 shrink-0" />
              ) : (
                <CheckCircle2 className="w-4 h-4 text-emerald-500 mt-0.5 shrink-0" />
              )}
              <div className="min-w-0 flex-1">
                <p className="text-xs font-semibold text-slate-800 dark:text-slate-200">
                  {item.action}
                </p>
                <p className="text-xs text-slate-500 dark:text-slate-400 line-clamp-2">
                  {item.details}
                </p>
                <p className="text-[11px] text-slate-400 mt-0.5">
                  {formatDate(item.created_at)}
                </p>
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  )
}
