import { Inbox } from 'lucide-react'

export default function EmptyState({ title = 'No records found', description, action }) {
  return (
    <div className="card-surface p-10 text-center flex flex-col items-center justify-center gap-3">
      <div className="w-12 h-12 rounded-full bg-slate-100 dark:bg-slate-800 flex items-center justify-center text-slate-400">
        <Inbox className="w-6 h-6" />
      </div>
      <h3 className="text-base font-semibold">{title}</h3>
      {description && (
        <p className="text-sm text-slate-500 dark:text-slate-400 max-w-md">{description}</p>
      )}
      {action && <div className="pt-2">{action}</div>}
    </div>
  )
}
