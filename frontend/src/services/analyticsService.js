import api from './api'

export const analyticsService = {
  getDashboardStats: () => api.get('/dashboard/stats').then((r) => r.data),
  getRecentActivity: (limit = 20) =>
    api.get('/dashboard/recent-activity', { params: { limit } }).then((r) => r.data),
  getAnalyticsMetrics: () => api.get('/analytics/metrics').then((r) => r.data),
  getPerformanceLeaderboard: () => api.get('/analytics/performance').then((r) => r.data),

  getMonitoringStatus: () => api.get('/monitoring/status').then((r) => r.data),
  getMonitoringLogs: (params = {}) => api.get('/monitoring/logs', { params }).then((r) => r.data),

  getReportSummary: () => api.get('/reports/experiments').then((r) => r.data),
  getReportExportUrl: (format = 'csv') =>
    `${api.defaults.baseURL}/reports/export?format=${format}`,
}
