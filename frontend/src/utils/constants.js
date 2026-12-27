export const API_BASE_URL =
  import.meta.env.VITE_API_BASE_URL ||
  (import.meta.env.PROD ? '/api' : 'http://127.0.0.1:8000/api')

export const MLFLOW_UI_URL =
  import.meta.env.VITE_MLFLOW_UI_URL ||
  (import.meta.env.PROD ? '' : 'http://127.0.0.1:5000')

export const TASK_TYPES = [
  { value: 'classification', label: 'Classification' },
  { value: 'regression', label: 'Regression' },
  { value: 'clustering', label: 'Clustering' },
  { value: 'custom', label: 'Custom' },
]

export const MODEL_STAGES = ['None', 'Staging', 'Production', 'Archived']
