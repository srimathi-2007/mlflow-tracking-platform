import { useEffect, useState } from 'react'
import { CheckCircle2, Cpu, FlaskConical, Play, Sparkles } from 'lucide-react'
import { Link, useNavigate } from 'react-router-dom'
import ExperimentForm from '../components/experiments/ExperimentForm'
import { useToast } from '../hooks/useToast'
import { experimentService } from '../services/experimentService'
import { modelService } from '../services/modelService'
import { formatMetric } from '../utils/formatters'

export default function CreateExperiment() {
  const [creating, setCreating] = useState(false)
  const [trainingTask, setTrainingTask] = useState(null)
  const [lastResult, setLastResult] = useState(null)
  const [datasets, setDatasets] = useState([])

  // Experiment 1: Classification state
  const [clsExpName, setClsExpName] = useState('Iris_Classification_Experiment')
  const [clsAlgos, setClsAlgos] = useState([
    'logistic_regression',
    'random_forest',
    'decision_tree',
  ])
  const [clsEstimators, setClsEstimators] = useState(100)
  const [clsMaxDepth, setClsMaxDepth] = useState(5)

  // Experiment 2: Regression state
  const [regExpName, setRegExpName] = useState('Housing_Regression_Experiment')
  const [regAlgos, setRegAlgos] = useState([
    'linear_regression',
    'random_forest_regressor',
  ])
  const [regEstimators, setRegEstimators] = useState(100)

  // Experiment 3: Clustering state
  const [cluExpName, setCluExpName] = useState('Customer_Segmentation_Clustering')
  const [nClusters, setNClusters] = useState(4)
  const [nSamples, setNSamples] = useState(500)

  // Experiment 4: CRM Lead Scoring state
  const [leadExpName, setLeadExpName] = useState('CRM_Lead_Scoring_Experiment')
  const [leadEstimators, setLeadEstimators] = useState(120)

  const { addToast } = useToast()
  const navigate = useNavigate()

  useEffect(() => {
    modelService
      .listDatasets()
      .then((res) => setDatasets(res.datasets || []))
      .catch(() => {})
  }, [])

  const handleCreateCustom = async (payload) => {
    setCreating(true)
    try {
      const created = await experimentService.create(payload)
      addToast(`Experiment '${created.name}' created in MLflow!`, 'success')
      navigate(`/experiments/${created.id}`)
    } catch (err) {
      addToast(err.message, 'error')
    } finally {
      setCreating(false)
    }
  }

  const toggleItem = (list, setList, value) => {
    if (list.includes(value)) {
      if (list.length > 1) setList(list.filter((i) => i !== value))
    } else {
      setList([...list, value])
    }
  }

  const runClassification = async () => {
    setTrainingTask('classification')
    try {
      const res = await experimentService.trainClassification({
        experiment_name: clsExpName,
        algorithms: clsAlgos,
        n_estimators: Number(clsEstimators),
        max_depth: Number(clsMaxDepth),
      })
      setLastResult(res)
      addToast(
        `Classification complete! Logged ${res.runs.length} MLflow runs.`,
        'success'
      )
    } catch (err) {
      addToast(err.message, 'error')
    } finally {
      setTrainingTask(null)
    }
  }

  const runRegression = async () => {
    setTrainingTask('regression')
    try {
      const res = await experimentService.trainRegression({
        experiment_name: regExpName,
        algorithms: regAlgos,
        n_estimators: Number(regEstimators),
      })
      setLastResult(res)
      addToast(
        `Regression complete! Logged ${res.runs.length} MLflow runs.`,
        'success'
      )
    } catch (err) {
      addToast(err.message, 'error')
    } finally {
      setTrainingTask(null)
    }
  }

  const runClustering = async () => {
    setTrainingTask('clustering')
    try {
      const res = await experimentService.trainClustering({
        experiment_name: cluExpName,
        n_clusters: Number(nClusters),
        n_samples: Number(nSamples),
      })
      setLastResult(res)
      addToast('K-Means clustering run logged to MLflow!', 'success')
    } catch (err) {
      addToast(err.message, 'error')
    } finally {
      setTrainingTask(null)
    }
  }

  const runLeadScoring = async () => {
    setTrainingTask('lead_scoring')
    try {
      const res = await experimentService.trainLeadScoring({
        experiment_name: leadExpName,
        n_estimators: Number(leadEstimators),
      })
      setLastResult(res)
      addToast(
        `CRM Lead Scoring complete! Best ROC-AUC: ${Number(res.best_run?.primary_metric_value || 0).toFixed(4)}`,
        'success'
      )
    } catch (err) {
      addToast(err.message, 'error')
    } finally {
      setTrainingTask(null)
    }
  }

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold tracking-tight">Create &amp; Execute ML Experiments</h1>
        <p className="text-sm text-slate-500 dark:text-slate-400">
          Create new MLflow experiments or execute real Scikit-learn training pipelines logged to MLflow
        </p>
      </div>

      {lastResult && (
        <div className="card-surface p-5 border-emerald-500/40 bg-emerald-500/5 space-y-3">
          <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-2">
            <div className="flex items-center gap-2 text-emerald-500 font-semibold text-sm">
              <CheckCircle2 className="w-5 h-5" />
              <span>
                Trained {lastResult.runs?.length} run(s) in {lastResult.experiment_name}
              </span>
            </div>
            <Link
              to={`/experiments/${lastResult.experiment_id}`}
              className="px-3 py-1.5 rounded-lg bg-emerald-600 hover:bg-emerald-700 text-white text-xs font-semibold"
            >
              Open Experiment Details
            </Link>
          </div>
          <div className="grid grid-cols-1 md:grid-cols-3 gap-3">
            {(lastResult.runs || []).map((r) => (
              <Link
                key={r.run_id}
                to={`/runs/${r.run_id}`}
                className="p-3 rounded-lg border border-slate-200 dark:border-slate-800 bg-white dark:bg-slate-900 hover:border-indigo-500 transition-colors"
              >
                <p className="text-xs font-semibold">{r.algorithm}</p>
                <p className="text-xs font-mono text-emerald-500 mt-1">
                  {r.primary_metric_name}: {formatMetric(r.primary_metric_value)}
                </p>
                <p className="text-[11px] font-mono text-slate-400 mt-0.5">
                  Run {r.run_id.slice(0, 10)} &bull; {r.execution_time}s
                </p>
              </Link>
            ))}
          </div>
        </div>
      )}

      <div className="grid grid-cols-1 lg:grid-cols-2 xl:grid-cols-4 gap-6">
        {/* Experiment 1: Classification */}
        <div className="card-surface p-5 flex flex-col justify-between gap-4">
          <div className="space-y-3">
            <div className="flex items-center gap-2.5">
              <div className="p-2 rounded-lg bg-indigo-500/10 text-indigo-500">
                <Sparkles className="w-5 h-5" />
              </div>
              <div>
                <h2 className="text-sm font-bold">Exp 1: Iris Classification</h2>
                <p className="text-xs text-slate-500">Accuracy, Precision, Recall, F1</p>
              </div>
            </div>
            <input
              type="text"
              value={clsExpName}
              onChange={(e) => setClsExpName(e.target.value)}
              className="w-full px-3 py-2 text-xs rounded-lg border border-slate-200 dark:border-slate-700 bg-white dark:bg-slate-900"
            />
            <div className="space-y-1.5 text-xs">
              <p className="font-semibold text-slate-500">Algorithms</p>
              {[
                ['logistic_regression', 'Logistic Regression'],
                ['random_forest', 'Random Forest Classifier'],
                ['decision_tree', 'Decision Tree Classifier'],
              ].map(([key, label]) => (
                <label key={key} className="flex items-center gap-2 cursor-pointer">
                  <input
                    type="checkbox"
                    checked={clsAlgos.includes(key)}
                    onChange={() => toggleItem(clsAlgos, setClsAlgos, key)}
                  />
                  <span>{label}</span>
                </label>
              ))}
            </div>
            <div className="grid grid-cols-2 gap-2 text-xs">
              <div>
                <label className="text-slate-400">n_estimators</label>
                <input
                  type="number"
                  min={10}
                  max={500}
                  value={clsEstimators}
                  onChange={(e) => setClsEstimators(e.target.value)}
                  className="w-full mt-1 px-2.5 py-1.5 rounded border border-slate-200 dark:border-slate-700 bg-white dark:bg-slate-900"
                />
              </div>
              <div>
                <label className="text-slate-400">max_depth</label>
                <input
                  type="number"
                  min={1}
                  max={50}
                  value={clsMaxDepth}
                  onChange={(e) => setClsMaxDepth(e.target.value)}
                  className="w-full mt-1 px-2.5 py-1.5 rounded border border-slate-200 dark:border-slate-700 bg-white dark:bg-slate-900"
                />
              </div>
            </div>
          </div>
          <button
            onClick={runClassification}
            disabled={trainingTask !== null}
            className="w-full inline-flex items-center justify-center gap-2 py-2.5 rounded-lg bg-indigo-600 hover:bg-indigo-700 disabled:opacity-50 text-white text-xs font-semibold"
          >
            <Play className="w-3.5 h-3.5" />
            {trainingTask === 'classification' ? 'Training Models...' : 'Execute Classification'}
          </button>
        </div>

        {/* Experiment 2: Regression */}
        <div className="card-surface p-5 flex flex-col justify-between gap-4">
          <div className="space-y-3">
            <div className="flex items-center gap-2.5">
              <div className="p-2 rounded-lg bg-cyan-500/10 text-cyan-500">
                <Cpu className="w-5 h-5" />
              </div>
              <div>
                <h2 className="text-sm font-bold">Exp 2: Housing Regression</h2>
                <p className="text-xs text-slate-500">MAE, MSE, RMSE, R2 Score</p>
              </div>
            </div>
            <input
              type="text"
              value={regExpName}
              onChange={(e) => setRegExpName(e.target.value)}
              className="w-full px-3 py-2 text-xs rounded-lg border border-slate-200 dark:border-slate-700 bg-white dark:bg-slate-900"
            />
            <div className="space-y-1.5 text-xs">
              <p className="font-semibold text-slate-500">Algorithms</p>
              {[
                ['linear_regression', 'Linear Regression'],
                ['random_forest_regressor', 'Random Forest Regressor'],
              ].map(([key, label]) => (
                <label key={key} className="flex items-center gap-2 cursor-pointer">
                  <input
                    type="checkbox"
                    checked={regAlgos.includes(key)}
                    onChange={() => toggleItem(regAlgos, setRegAlgos, key)}
                  />
                  <span>{label}</span>
                </label>
              ))}
            </div>
            <div className="text-xs">
              <label className="text-slate-400">n_estimators (RF Regressor)</label>
              <input
                type="number"
                min={10}
                max={300}
                value={regEstimators}
                onChange={(e) => setRegEstimators(e.target.value)}
                className="w-full mt-1 px-2.5 py-1.5 rounded border border-slate-200 dark:border-slate-700 bg-white dark:bg-slate-900"
              />
            </div>
          </div>
          <button
            onClick={runRegression}
            disabled={trainingTask !== null}
            className="w-full inline-flex items-center justify-center gap-2 py-2.5 rounded-lg bg-cyan-600 hover:bg-cyan-700 disabled:opacity-50 text-white text-xs font-semibold"
          >
            <Play className="w-3.5 h-3.5" />
            {trainingTask === 'regression' ? 'Training Regressors...' : 'Execute Regression'}
          </button>
        </div>

        {/* Experiment 3: Clustering */}
        <div className="card-surface p-5 flex flex-col justify-between gap-4">
          <div className="space-y-3">
            <div className="flex items-center gap-2.5">
              <div className="p-2 rounded-lg bg-emerald-500/10 text-emerald-500">
                <FlaskConical className="w-5 h-5" />
              </div>
              <div>
                <h2 className="text-sm font-bold">Exp 3: K-Means Clustering</h2>
                <p className="text-xs text-slate-500">Silhouette Score &amp; Inertia</p>
              </div>
            </div>
            <input
              type="text"
              value={cluExpName}
              onChange={(e) => setCluExpName(e.target.value)}
              className="w-full px-3 py-2 text-xs rounded-lg border border-slate-200 dark:border-slate-700 bg-white dark:bg-slate-900"
            />
            <div className="grid grid-cols-2 gap-2 text-xs">
              <div>
                <label className="text-slate-400">n_clusters (K)</label>
                <input
                  type="number"
                  min={2}
                  max={15}
                  value={nClusters}
                  onChange={(e) => setNClusters(e.target.value)}
                  className="w-full mt-1 px-2.5 py-1.5 rounded border border-slate-200 dark:border-slate-700 bg-white dark:bg-slate-900"
                />
              </div>
              <div>
                <label className="text-slate-400">n_samples</label>
                <input
                  type="number"
                  min={100}
                  max={3000}
                  value={nSamples}
                  onChange={(e) => setNSamples(e.target.value)}
                  className="w-full mt-1 px-2.5 py-1.5 rounded border border-slate-200 dark:border-slate-700 bg-white dark:bg-slate-900"
                />
              </div>
            </div>
            <p className="text-[11px] text-slate-400">
              {datasets.length} datasets registered in platform storage.
            </p>
          </div>
          <button
            onClick={runClustering}
            disabled={trainingTask !== null}
            className="w-full inline-flex items-center justify-center gap-2 py-2.5 rounded-lg bg-emerald-600 hover:bg-emerald-700 disabled:opacity-50 text-white text-xs font-semibold"
          >
            <Play className="w-3.5 h-3.5" />
            {trainingTask === 'clustering' ? 'Clustering...' : 'Execute Clustering'}
          </button>
        </div>

        {/* Experiment 4: CRM Lead Scoring */}
        <div className="card-surface p-5 flex flex-col justify-between gap-4">
          <div className="space-y-3">
            <div className="flex items-center gap-2.5">
              <div className="p-2 rounded-lg bg-amber-500/10 text-amber-500">
                <Sparkles className="w-5 h-5" />
              </div>
              <div>
                <h2 className="text-sm font-bold">Exp 4: CRM Lead Scoring</h2>
                <p className="text-xs text-slate-500">ROC-AUC (&ge;0.78), Scored CSV &amp; Plot</p>
              </div>
            </div>
            <input
              type="text"
              value={leadExpName}
              onChange={(e) => setLeadExpName(e.target.value)}
              className="w-full px-3 py-2 text-xs rounded-lg border border-slate-200 dark:border-slate-700 bg-white dark:bg-slate-900"
            />
            <div className="text-xs">
              <label className="text-slate-400">n_estimators (Random Forest)</label>
              <input
                type="number"
                min={20}
                max={300}
                value={leadEstimators}
                onChange={(e) => setLeadEstimators(e.target.value)}
                className="w-full mt-1 px-2.5 py-1.5 rounded border border-slate-200 dark:border-slate-700 bg-white dark:bg-slate-900"
              />
            </div>
            <p className="text-[11px] text-slate-400">
              Trains Logistic Regression &amp; Random Forest on CRM leads CSV and exports scored_leads.csv &amp; feature_importance.png to Artifacts.
            </p>
          </div>
          <button
            onClick={runLeadScoring}
            disabled={trainingTask !== null}
            className="w-full inline-flex items-center justify-center gap-2 py-2.5 rounded-lg bg-amber-600 hover:bg-amber-700 disabled:opacity-50 text-white text-xs font-semibold"
          >
            <Play className="w-3.5 h-3.5" />
            {trainingTask === 'lead_scoring' ? 'Scoring Leads...' : 'Execute Lead Scoring'}
          </button>
        </div>
      </div>

      {/* Create empty / custom experiment */}
      <div className="card-surface p-6 max-w-2xl">
        <h2 className="text-base font-semibold mb-1">Create Empty MLflow Experiment</h2>
        <p className="text-xs text-slate-500 dark:text-slate-400 mb-4">
          Register a dedicated experiment container in MLflow before running models
        </p>
        <ExperimentForm onSubmit={handleCreateCustom} loading={creating} />
      </div>
    </div>
  )
}
