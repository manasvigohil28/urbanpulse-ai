// =============================================
// SERVICE: services/dashboard/index.js
// Dashboard data — now fetched from FastAPI.
// All methods call GET /api/v1/dashboard and destructure from response.data
// =============================================

import { api } from '../api'

export const dashboardService = {
  /**
   * Get the full city dashboard state in one call.
   * FastAPI: GET /api/v1/dashboard
   * Returns: DashboardState (cityHealth, systemStatus, kpis, alerts, events, recommendations)
   */
  async getDashboardState() {
    const response = await api.get('/dashboard')
    return response.data
  },

  /**
   * Get city health score + system status
   * FastAPI: GET /api/v1/dashboard (destructured)
   */
  async getSummary() {
    const data = await this.getDashboardState()
    return {
      cityHealth:   data.city_health,
      systemStatus: data.system_status,
    }
  },

  /**
   * Get KPI metric cards
   * FastAPI: GET /api/v1/dashboard (destructured)
   */
  async getKPIs() {
    const data = await this.getDashboardState()
    return data.kpis
  },

  /**
   * Get active alerts with AI decision traces
   * FastAPI: GET /api/v1/dashboard (destructured)
   */
  async getAlerts() {
    const data = await this.getDashboardState()
    return data.alerts
  },

  /**
   * Get recent event timeline
   * FastAPI: GET /api/v1/dashboard (destructured)
   */
  async getEvents() {
    const data = await this.getDashboardState()
    return data.recent_events
  },

  /**
   * Get AI signal recommendations (with decision traces)
   * FastAPI: GET /api/v1/dashboard (destructured)
   */
  async getSignalRecommendations() {
    const data = await this.getDashboardState()
    return data.signal_recommendations
  },

  /**
   * Apply a signal recommendation
   * FastAPI: POST /api/v1/signals/:id/apply (future endpoint)
   */
  async applyRecommendation(id) {
    // Placeholder — POST endpoint added when optimization engine is active
    return { success: true, appliedAt: new Date().toISOString() }
  },
}
