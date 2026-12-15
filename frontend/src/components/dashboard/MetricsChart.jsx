import {
  Bar,
  BarChart,
  CartesianGrid,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from 'recharts'

export default function MetricsChart({ data = [] }) {
  return (
    <div className="card-surface p-5">
      <div className="mb-4">
        <h3 className="text-sm font-semibold text-slate-900 dark:text-white">
          Model Performance Overview
        </h3>
        <p className="text-xs text-slate-500 dark:text-slate-400">
          Best vs average primary score per algorithm
        </p>
      </div>
      <div className="h-64">
        {data.length === 0 ? (
          <div className="h-full flex items-center justify-center text-xs text-slate-400">
            No model runs recorded yet.
          </div>
        ) : (
          <ResponsiveContainer width="100%" height="100%">
            <BarChart data={data}>
              <CartesianGrid strokeDasharray="3 3" stroke="#334155" opacity={0.25} />
              <XAxis dataKey="algorithm" tick={{ fontSize: 11, fill: '#94a3b8' }} />
              <YAxis domain={[0, 1]} tick={{ fontSize: 11, fill: '#94a3b8' }} />
              <Tooltip
                contentStyle={{
                  backgroundColor: '#0f172a',
                  border: '1px solid #334155',
                  borderRadius: '8px',
                  fontSize: '12px',
                  color: '#f8fafc',
                }}
              />
              <Bar dataKey="best_score" name="Best Score" fill="#6366f1" radius={[6, 6, 0, 0]} />
              <Bar dataKey="avg_score" name="Avg Score" fill="#06b6d4" radius={[6, 6, 0, 0]} />
            </BarChart>
          </ResponsiveContainer>
        )}
      </div>
    </div>
  )
}
