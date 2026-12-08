import { useState, useEffect } from 'react'
import { dashboardService } from '@services/dashboard'
import { predictionService } from '@services/prediction'

// =============================================
// FEATURE: overview
// Orchestrates all data for the Overview (Dashboard) page
// Page → Feature → Components → Services → Backend
// =============================================

/**
 * useOverviewData — All data needed for the Overview page
 * Replaces multiple individual data fetches in the page component.
 */
export function useOverviewData() {
  const [state, setState] = useState({
    cityHealth:           null,
    systemStatus:         null,
    kpis:                 [],
    alerts:               [],
    events:               [],
    signalRecommendations:[],
    predictions:          [],
    loading:              true,
    error:                null,
  })

  useEffect(() => {
    let cancelled = false

    async function load() {
      try {
        const [summary, kpis, alerts, events, recs, predictions] = await Promise.all([
          dashboardService.getSummary(),
          dashboardService.getKPIs(),
          dashboardService.getAlerts(),
          dashboardService.getEvents(),
          dashboardService.getSignalRecommendations(),
          predictionService.getCongestionPredictions(),
        ])

        if (!cancelled) {
          setState({
            cityHealth:           summary.cityHealth,
            systemStatus:         summary.systemStatus,
            kpis,
            alerts,
            events,
            signalRecommendations: recs,
            predictions,
            loading: false,
            error: null,
          })
        }
      } catch (err) {
        if (!cancelled) {
          setState(prev => ({ ...prev, loading: false, error: err.message }))
        }
      }
    }

    load()
    return () => { cancelled = true }
  }, [])

  return state
}

/**
 * useAlertActions — Alert acknowledgment / read state management
 */
export function useAlertActions(initialAlerts) {
  const [alerts, setAlerts] = useState(initialAlerts)

  const markRead = (id) => setAlerts(prev => prev.map(a => a.id === id ? { ...a, status: 'read' } : a))
  const acknowledge = (id) => setAlerts(prev => prev.map(a => a.id === id ? { ...a, status: 'acknowledged' } : a))

  return { alerts, markRead, acknowledge }
}
