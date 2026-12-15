import { Link } from 'react-router-dom'

export default function NotFound() {
  return (
    <div className="min-h-[60vh] flex flex-col items-center justify-center text-center space-y-4">
      <p className="text-5xl font-bold text-indigo-500">404</p>
      <h1 className="text-xl font-bold">Page Not Found</h1>
      <p className="text-sm text-slate-500 max-w-md">
        The requested dashboard route does not exist in MLflow Experiment Tracking Platform.
      </p>
      <Link
        to="/"
        className="px-4 py-2 rounded-lg bg-indigo-600 hover:bg-indigo-700 text-white text-sm font-semibold"
      >
        Back to Overview
      </Link>
    </div>
  )
}
