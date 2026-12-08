// =============================================
// SERVICE: services/simulation/index.js
// Simulation data — now fetched from FastAPI.
// GET /api/v1/simulate → scenario library
// POST /api/v1/simulate → run a new simulation
// =============================================

import { api } from '../api'

export const simulationService = {
  /**
   * Get available scenario template types.
   * FastAPI: GET /api/v1/simulate (destructured)
   */
  async getScenarioTypes() {
    const response = await api.get('/simulate')
    return response.data.scenario_types
  },

  /**
   * Get all saved/completed scenarios with before/after comparison data.
   * FastAPI: GET /api/v1/simulate (destructured)
   */
  async getSavedScenarios() {
    const response = await api.get('/simulate')
    return response.data.saved_scenarios
  },

  /**
   * Run a new simulation (Monte Carlo).
   * FastAPI: POST /api/v1/simulate
   * @param {Object} params - Scenario parameters
   */
  async runSimulation(params) {
    const response = await api.post('/simulate', params)
    return response.data
  },

  /**
   * Get results for a specific simulation.
   * FastAPI: GET /api/v1/simulate (find by id in saved_scenarios)
   */
  async getResults(id) {
    const response = await api.get('/simulate')
    const scenario = response.data.saved_scenarios.find(s => s.id === id)
    return scenario ? { id, results: scenario.comparison } : { id, results: null }
  },

  /**
   * Get chart comparison data for recharts.
   * FastAPI: GET /api/v1/simulate (destructured)
   */
  async getChartData() {
    const response = await api.get('/simulate')
    return response.data.chart_data
  },
}
