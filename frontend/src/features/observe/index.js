import { useState } from 'react'
import { useObserve } from '../../hooks/useObserve'

// =============================================
// FEATURE: observe
// Orchestrates camera monitoring data and state
// =============================================

export function useObserveData() {
  const { data, isLoading: loading, error } = useObserve()

  const [gridSize, setGridSize]     = useState(3)
  const [filter, setFilter]         = useState('all')
  const [activeTab, setActiveTab]   = useState('cameras') // 'cameras' | 'twin'

  const cameras = data?.feeds || data?.cameras || []
  const stats = {
    total: cameras.length,
    online: cameras.filter(c => c.status === 'online').length,
    anomalies: cameras.filter(c => c.anomaly).length,
    detecting: cameras.filter(c => c.aiStatus === 'detecting').length,
  }

  // Derived: filtered cameras
  const filteredCameras = cameras.filter(c => {
    if (filter === 'online')  return c.status === 'online'
    if (filter === 'offline') return c.status === 'offline'
    if (filter === 'anomaly') return c.anomaly
    return true
  })

  return {
    cameras,
    anomalies: [],
    stats,
    loading,
    error: error?.message || null,
    filteredCameras,
    // UI state
    gridSize, setGridSize,
    filter, setFilter,
    activeTab, setActiveTab,
  }
}
