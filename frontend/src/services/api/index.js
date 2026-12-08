// =============================================
// SERVICE: services/api/index.js
// Base HTTP client — swap BASE_URL to hit real FastAPI
// =============================================

import { API_CONFIG } from '@config/api'

/**
 * Base fetch wrapper with error handling.
 * When backend is ready: remove the mock delay and hit the real endpoint.
 */
async function request(endpoint, options = {}) {
  const url = `${API_CONFIG.BASE_URL}/api/${API_CONFIG.VERSION}${endpoint}`

  const response = await fetch(url, {
    headers: {
      'Content-Type': 'application/json',
      ...options.headers,
    },
    ...options,
  })

  if (!response.ok) {
    const error = await response.json().catch(() => ({ detail: 'Unknown error' }))
    throw new Error(error.detail || `HTTP ${response.status}`)
  }

  return response.json()
}

export const api = {
  get:    (endpoint, options = {}) => request(endpoint, { method: 'GET', ...options }),
  post:   (endpoint, body, options = {}) => request(endpoint, { method: 'POST', body: JSON.stringify(body), ...options }),
  put:    (endpoint, body, options = {}) => request(endpoint, { method: 'PUT',  body: JSON.stringify(body), ...options }),
  delete: (endpoint, options = {}) => request(endpoint, { method: 'DELETE', ...options }),
}

/**
 * Simulate API latency for mock data during development.
 */
export function mockDelay(ms = 400) {
  return new Promise(resolve => setTimeout(resolve, ms))
}
