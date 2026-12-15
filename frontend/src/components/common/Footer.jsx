export default function Footer() {
  return (
    <footer className="border-t border-slate-200 dark:border-slate-800 px-6 py-4 text-xs text-slate-500 dark:text-slate-400 flex flex-col sm:flex-row items-center justify-between gap-2">
      <span>MLflow Experiment Tracking Platform &copy; {new Date().getFullYear()}</span>
      <span>Powered by FastAPI, React, SQLAlchemy &amp; MLflow Model Registry</span>
    </footer>
  )
}
