// =============================================
// SERVICE: services/sustainability/index.js
// Sustainability data — now fetched from FastAPI.
// =============================================

import { api } from '../api'

export const sustainabilityService = {
  /**
   * Get all sustainability metrics and data.
   * FastAPI: GET /api/v1/measure
   */
  async getMeasureData() {
    const response = await api.get('/measure')
    return response.data
  },
}
