import api from './api'

export const modelService = {
  list: (params = {}) => api.get('/models', { params }).then((r) => r.data),
  getByName: (name) => api.get(`/models/${encodeURIComponent(name)}`).then((r) => r.data),
  register: (payload) => api.post('/models/register', payload).then((r) => r.data),
  updateStage: (name, payload) =>
    api.post(`/models/${encodeURIComponent(name)}/stage`, payload).then((r) => r.data),
  listMlflowRegistry: () => api.get('/registry/mlflow-models').then((r) => r.data),

  listArtifacts: () => api.get('/artifacts').then((r) => r.data),
  getArtifactDownloadUrl: (artifactId) =>
    `${api.defaults.baseURL}/artifacts/${artifactId}/download`,

  listDatasets: () => api.get('/datasets').then((r) => r.data),
  getDataset: (id) => api.get(`/datasets/${id}`).then((r) => r.data),
  uploadDataset: (formData) =>
    api
      .post('/datasets/upload', formData, {
        headers: { 'Content-Type': 'multipart/form-data' },
      })
      .then((r) => r.data),
}
