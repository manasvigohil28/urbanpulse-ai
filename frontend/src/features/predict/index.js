import { usePrediction } from '../../hooks/usePrediction'

// =============================================
// FEATURE: predict
// Orchestrates all traffic intelligence / prediction data
// =============================================

export function usePredictData() {
  const { data, isLoading: loading, error } = usePrediction()

  const predictions = data?.predictions || []
  const intersections = data?.intersections || []
  const losDistribution = data?.los_distribution || data?.losDistribution || []

  // Network-level summary derived from the live per-junction forecasts
  const avgRisk = predictions.length
    ? predictions.reduce((s, p) => s + (p.congestion_risk || 0), 0) / predictions.length
    : 0
  const totalEta = predictions.reduce((s, p) => s + (p.eta_change_minutes || 0), 0)
  const losF = losDistribution.find((b) => b.grade === 'F')?.count ?? 0
  const avgConfidence = predictions.length
    ? predictions.reduce((s, p) => s + (p.confidence || 0), 0) / predictions.length
    : 0

  return {
    networkStats: {
      congestionIndex: avgRisk * 100,
      totalDelayMin: totalEta,
      losFZones: losF,
      confidence: avgConfidence * 100,
      junctions: predictions.length,
    },
    predictions: data?.predictions || [],
    trafficVolume: data?.traffic_volume || data?.trafficVolume || [],
    intersections: data?.intersections || [],
    losDistribution: data?.los_distribution || data?.losDistribution || [],
    loading,
    error: error?.message || null,
  }
}
