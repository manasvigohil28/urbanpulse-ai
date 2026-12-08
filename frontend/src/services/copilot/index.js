// =============================================
// SERVICE: services/copilot/index.js
// AI Copilot — now fetched from FastAPI.
// GET  /api/v1/copilot → history + mission brief
// POST /api/v1/copilot → send message, get AI response with decision trace
// =============================================

import { api } from '../api'

export const copilotService = {
  /**
   * Get copilot conversation history and mission brief.
   * FastAPI: GET /api/v1/copilot
   */
  async getHistory() {
    const response = await api.get('/copilot')
    return response.data.history
  },

  /**
   * Get the AI-generated mission brief for the current shift.
   * FastAPI: GET /api/v1/copilot (destructured)
   */
  async getMissionBrief() {
    const response = await api.get('/copilot')
    return response.data.mission_brief
  },

  /**
   * Send a message to the AI Copilot and receive a response.
   * Response includes AIDecisionTrace with reasoning[] and expectedImpact.
   * FastAPI: POST /api/v1/copilot
   *
   * @param {string} message
   * @param {Object[]} history
   */
  async sendMessage(message, history = []) {
    const response = await api.post('/copilot', { message, history })
    return response.data
  },
}
