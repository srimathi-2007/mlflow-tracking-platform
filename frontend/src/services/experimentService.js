import api from './api'

export const experimentService = {
  list: (params = {}) => api.get('/experiments', { params }).then((r) => r.data),
  create: (payload) => api.post('/experiments', payload).then((r) => r.data),
  getById: (id) => api.get(`/experiments/${id}`).then((r) => r.data),
  remove: (id) => api.delete(`/experiments/${id}`).then((r) => r.data),

  listRuns: (params = {}) => api.get('/runs', { params }).then((r) => r.data),
  getRun: (runId) => api.get(`/runs/${runId}`).then((r) => r.data),
  compareRuns: (runIds) => api.post('/runs/compare', { run_ids: runIds }).then((r) => r.data),

  trainClassification: (payload) =>
    api.post('/ml/train/classification', payload).then((r) => r.data),
  trainRegression: (payload) =>
    api.post('/ml/train/regression', payload).then((r) => r.data),
  trainClustering: (payload) =>
    api.post('/ml/train/clustering', payload).then((r) => r.data),
  trainLeadScoring: (payload) =>
    api.post('/ml/train/lead-scoring', payload).then((r) => r.data),
}
