// =============================================
// SERVICE: services/prediction/index.js
// Prediction data — now fetched from FastAPI.
// All methods call GET /api/v1/predict
// =============================================

import { api } from '../api'

export const predictionService = {
  /**
   * Get all congestion PredictionResults with AI decision traces.
   * FastAPI: GET /api/v1/predict (destructured)
   */
  async getCongestionPredictions() {
    const response = await api.get('/predict')
    return response.data.predictions
  },

  /**
   * Get hourly traffic volume (today vs baseline).
   * FastAPI: GET /api/v1/predict (destructured)
   */
  async getTrafficVolume() {
    const response = await api.get('/predict')
    return response.data.traffic_volume
  },

  /**
   * Get top congested intersections ranked by severity.
   * FastAPI: GET /api/v1/predict (destructured + client-side slice)
   */
  async getTopIntersections(limit = 10) {
    const response = await api.get('/predict')
    return response.data.intersections.slice(0, limit)
  },

  /**
   * Get LOS distribution for donut chart.
   * FastAPI: GET /api/v1/predict (destructured)
   */
  async getLOSDistribution() {
    const response = await api.get('/predict')
    return response.data.los_distribution
  },

  /**
   * Get event impact prediction.
   * FastAPI: POST /api/v1/predictions/events (future endpoint)
   */
  async getEventImpact(eventParams) {
    // Placeholder — real POST endpoint added in prediction engine phase
    return {
      eventId:        'evt-temp',
      impact:         'high',
      surgePercent:   34,
      losChange:      'B → D',
      recommendation: 'Activate Event Signal Plan B at 6:00 PM',
    }
  },
}
