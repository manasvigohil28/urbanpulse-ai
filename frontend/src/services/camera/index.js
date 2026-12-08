// =============================================
// SERVICE: services/camera/index.js
// Camera / observation data — now fetched from FastAPI.
// All methods call GET /api/v1/observe
// =============================================

import { api } from '../api'

export const cameraService = {
  /**
   * Get all camera feeds with live ObservationResult per camera.
   * FastAPI: GET /api/v1/observe
   */
  async getFeeds() {
    const response = await api.get('/observe')
    return response.data.feeds
  },

  /**
   * Get single camera feed with ObservationResult.
   * FastAPI: GET /api/v1/observe/:id
   */
  async getFeed(id) {
    const response = await api.get(`/observe/${id}`)
    return response.data
  },

  /**
   * Get cameras with active anomalies.
   * FastAPI: GET /api/v1/observe (filtered client-side)
   */
  async getAnomalies() {
    const response = await api.get('/observe')
    return response.data.anomalies
  },

  /**
   * Get camera network statistics.
   * FastAPI: GET /api/v1/observe (destructured)
   */
  async getStats() {
    const response = await api.get('/observe')
    return response.data.stats
  },

  /**
   * Dismiss a camera anomaly.
   * FastAPI: POST /api/v1/observe/:id/dismiss (future endpoint)
   */
  async dismissAnomaly(id) {
    return { success: true, dismissedAt: new Date().toISOString() }
  },
}
