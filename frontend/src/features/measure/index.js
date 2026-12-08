// =============================================
// FEATURE: measure
// Orchestrates all sustainability and emissions data.
// =============================================

import { useState, useEffect } from 'react'
import { sustainabilityService } from '@services/sustainability'

export function useSustainabilityData() {
  const [state, setState] = useState({
    metrics:          null,
    hourlyData:       [],
    weeklyData:       [],
    attribution:      [],
    complianceStatus: 'COMPLIANT',
    loading:          true,
    error:            null,
  })

  useEffect(() => {
    let cancelled = false
    async function load() {
      try {
        const data = await sustainabilityService.getMeasureData()
        if (!cancelled) {
          setState({
            metrics:          data.metrics,
            hourlyData:       data.hourly_data,
            weeklyData:       data.weekly_data,
            attribution:      data.attribution,
            complianceStatus: data.compliance_status,
            loading:          false,
            error:            null,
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
