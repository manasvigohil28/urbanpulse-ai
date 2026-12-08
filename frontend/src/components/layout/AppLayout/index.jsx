import { Outlet } from 'react-router-dom'
import { motion, AnimatePresence } from 'framer-motion'
import Sidebar from '@components/layout/Sidebar'
import TopBar from '@components/layout/TopBar'
import NotificationPanel from '@components/common/Toast'
import QuickActionsPanel from '@components/common/QuickActions'
import { StatusBar } from '@components/layout/StatusBar'
import { CommandPalette } from '@components/layout/CommandPalette'
import { NotificationCenter } from '@components/layout/NotificationCenter'
import { useApp } from '@context/AppContext'

// =============================================
// APP LAYOUT — Root layout wrapper
// =============================================

export default function AppLayout() {
  const { sidebarExpanded, notificationPanelOpen, quickActionsOpen } = useApp()

  return (
    <div className="flex h-screen w-screen overflow-hidden bg-bg-base pt-8 relative">
      <StatusBar />
      <CommandPalette />
      <NotificationCenter />
      
      {/* Sidebar */}
      <Sidebar />

      {/* Main content area */}
      <div
        className="flex flex-col flex-1 min-w-0 transition-all duration-200"
        style={{ marginLeft: sidebarExpanded ? '240px' : '64px' }}
      >
        {/* Top navigation bar */}
        <TopBar />

        {/* Page content */}
        <main className="flex-1 overflow-auto relative bg-grid-pattern bg-grid">
          <AnimatePresence mode="wait">
            <motion.div
              key={window.location.pathname}
              initial={{ opacity: 0, y: 6 }}
              animate={{ opacity: 1, y: 0 }}
              exit={{ opacity: 0 }}
              transition={{ duration: 0.25, ease: [0.4, 0, 0.2, 1] }}
              className="h-full"
            >
              <Outlet />
            </motion.div>
          </AnimatePresence>
        </main>
      </div>

      {/* Overlay panels */}
      <AnimatePresence>
        {notificationPanelOpen && <NotificationPanel />}
      </AnimatePresence>

      <AnimatePresence>
        {quickActionsOpen && <QuickActionsPanel />}
      </AnimatePresence>
    </div>
  )
}
