import { useState } from 'react'
import { useObserve } from '../../hooks/useObserve'

// =============================================
// FEATURE: observe
// Normalises the Observe API payload into the shape the page renders.
// The API sends snake_case with metrics nested under `observation`;
// the UI expects flat camelCase.
// =============================================

function normalise(feed) {
  const o = feed.observation || null
  return {
    id: feed.id,
    name: feed.name,
    zone: feed.zone,
    subzone: feed.subzone,
    status: feed.status,
    aiStatus: feed.ai_status,
    resolution: feed.resolution,
    fps: feed.fps,
    lat: feed.lat,
    lng: feed.lng,

    // Live metrics from the Understanding Engine
    vehicleCount: o?.vehicle_count ?? 0,
    speedKmh: o?.average_speed_kmh ?? 0,
    queueMeters: o?.queue_length_meters ?? 0,
    density: o?.lane_density ?? 0,          // 0–1
    detected: o?.detected_objects ?? [],
    confidence: o?.confidence ?? 0,

    anomaly: Boolean(o?.anomaly_detected),
    anomalyType: o?.anomaly_type ?? null,
    observation: o,
  }
}

export function useObserveData() {
  const { data, isLoading: loading, error } = useObserve()

  const [gridSize, setGridSize]   = useState(3)
  const [filter, setFilter]       = useState('all')
  const [activeTab, setActiveTab] = useState('cameras')

  const cameras = (data?.feeds || data?.cameras || []).map(normalise)

  const stats = {
    total: cameras.length,
    online: cameras.filter((c) => c.status === 'online').length,
    offline: cameras.filter((c) => c.status === 'offline').length,
    anomalies: cameras.filter((c) => c.anomaly).length,
    detecting: cameras.filter((c) => c.aiStatus === 'detecting').length,
  }

  const filteredCameras = cameras.filter((c) => {
    if (filter === 'online') return c.status === 'online'
    if (filter === 'offline') return c.status === 'offline'
    if (filter === 'anomaly') return c.anomaly
    return true
  })

  return {
    cameras,
    anomalies: cameras.filter((c) => c.anomaly),
    stats,
    loading,
    error: error?.message || null,
    filteredCameras,
    gridSize, setGridSize,
    filter, setFilter,
    activeTab, setActiveTab,
  }
}
