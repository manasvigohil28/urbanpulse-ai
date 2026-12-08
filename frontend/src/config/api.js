// =============================================
// CONFIG: api.js
// Base API configuration — switch mock → real by changing BASE_URL
// =============================================

export const API_CONFIG = {
  BASE_URL: import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000',
  VERSION: 'v1',
  TIMEOUT: 10000, // ms
  WS_URL: import.meta.env.VITE_WS_URL || 'ws://localhost:8000/ws',
}

export const ENDPOINTS = {
  // Dashboard
  dashboard: {
    summary:      '/dashboard/summary',
    kpis:         '/dashboard/kpis',
    alerts:       '/dashboard/alerts',
    events:       '/dashboard/events',
  },
  // Traffic
  traffic: {
    volume:       '/traffic/volume',
    intersections:'/traffic/intersections',
    corridors:    '/traffic/corridors',
    los:          '/traffic/los',
  },
  // Cameras
  camera: {
    feeds:        '/cameras',
    feed:         (id) => `/cameras/${id}`,
    anomalies:    '/cameras/anomalies',
  },
  // Predictions
  prediction: {
    congestion:   '/predictions/congestion',
    events:       '/predictions/events',
    emissions:    '/predictions/emissions',
  },
  // Signals
  signals: {
    list:         '/signals',
    recommend:    '/signals/recommendations',
    apply:        (id) => `/signals/${id}/apply`,
    override:     (id) => `/signals/${id}/override`,
  },
  // Simulation
  simulation: {
    scenarios:    '/simulation/scenarios',
    run:          '/simulation/run',
    results:      (id) => `/simulation/results/${id}`,
  },
  // Sustainability
  sustainability: {
    metrics:      '/sustainability/metrics',
    emissions:    '/sustainability/emissions',
    attribution:  '/sustainability/attribution',
  },
  // AI Copilot
  copilot: {
    chat:         '/copilot/chat',
    history:      '/copilot/history',
  },
}
