import { createContext, useContext, useState, useCallback, useEffect } from 'react'
import { dashboardService } from '@services/dashboard'

// =============================================
// APP CONTEXT — Global state for UrbanPulse AI
// =============================================

const AppContext = createContext(null)

export function AppProvider({ children }) {
  // Layout
  const [sidebarExpanded, setSidebarExpanded] = useState(false)

  // Panels
  const [notificationPanelOpen, setNotificationPanelOpen] = useState(false)
  const [quickActionsOpen, setQuickActionsOpen]           = useState(false)

  // Alerts
  const [alerts, setAlerts] = useState([])

  useEffect(() => {
    async function loadAlerts() {
      try {
        const fetched = await dashboardService.getAlerts()
        setAlerts(fetched)
      } catch (err) {
        console.error('Failed to load alerts from backend:', err)
      }
    }
    loadAlerts()
  }, [])

  // City / session context
  const [activeCity,    setActiveCity]    = useState('Mumbai')
  const [currentShift,  setCurrentShift]  = useState('Morning — 06:00–14:00')
  const [isSystemOnline, setIsSystemOnline] = useState(true)

  // Map layer state
  const [activeLayers, setActiveLayers] = useState(['traffic', 'incidents'])

  // Derived
  const unreadCount = alerts.filter(a => a.status === 'unread').length

  // Alert actions
  const markAlertRead = useCallback((id) => {
    setAlerts(prev => prev.map(a => a.id === id ? { ...a, status: 'read' } : a))
  }, [])

  const acknowledgeAlert = useCallback((id) => {
    setAlerts(prev => prev.map(a => a.id === id ? { ...a, status: 'acknowledged' } : a))
  }, [])

  // Map layer toggle
  const toggleLayer = useCallback((layer) => {
    setActiveLayers(prev =>
      prev.includes(layer) ? prev.filter(l => l !== layer) : [...prev, layer]
    )
  }, [])

  const value = {
    // Layout
    sidebarExpanded, setSidebarExpanded,
    // Panels
    notificationPanelOpen, setNotificationPanelOpen,
    quickActionsOpen, setQuickActionsOpen,
    // Alerts
    alerts, unreadCount, markAlertRead, acknowledgeAlert,
    // City
    activeCity, setActiveCity,
    currentShift, setCurrentShift,
    isSystemOnline, setIsSystemOnline,
    // Map
    activeLayers, toggleLayer,
  }

  return <AppContext.Provider value={value}>{children}</AppContext.Provider>
}

export function useApp() {
  const ctx = useContext(AppContext)
  if (!ctx) throw new Error('useApp must be used within AppProvider')
  return ctx
}

export default AppContext
