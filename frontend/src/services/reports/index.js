// =============================================
// SERVICE: services/reports/index.js
// Reports dashboard service — gets templates and triggers report runs.
// =============================================

import { api } from '../api'

export const reportsService = {
  /**
   * Get report templates and recent history.
   * FastAPI: GET /api/v1/reports
   */
  async getReportsData() {
    const response = await api.get('/reports')
    return response.data
  },

  /**
   * Trigger generation of a new report.
   * FastAPI: POST /api/v1/reports/:type
   */
  async generateReport(type) {
    const response = await api.post(`/reports/${type}`, {})
    return response.data
  },
}
