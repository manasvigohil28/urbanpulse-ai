import { usePrediction } from '../../hooks/usePrediction'

// =============================================
// FEATURE: predict
// Orchestrates all traffic intelligence / prediction data
// =============================================

export function usePredictData() {
  const { data, isLoading: loading, error } = usePrediction()

  return {
    predictions: data?.predictions || [],
    trafficVolume: data?.traffic_volume || data?.trafficVolume || [],
    intersections: data?.intersections || [],
    losDistribution: data?.los_distribution || data?.losDistribution || [],
    loading,
    error: error?.message || null,
  }
}
