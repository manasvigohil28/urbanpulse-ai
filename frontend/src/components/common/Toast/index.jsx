import { motion } from 'framer-motion'
import { useEffect, useRef } from 'react'
import {
  Bell, X, Check, CheckCheck, Filter,
  Activity, Camera, Brain, AlertTriangle, Settings
} from 'lucide-react'
import { cn, formatRelativeTime } from '@utils'
import { useApp } from '@context/AppContext'
import { SeverityBadge } from '@components/common/Badge'
import { Button } from '@components/common/Button'

// =============================================
// NOTIFICATION PANEL â€” Slide-in panel
// =============================================

const TYPE_ICONS = {
  congestion: Activity,
  incident:   AlertTriangle,
  emission:   Activity,
  signal:     Settings,
  prediction: Brain,
  camera:     Camera,
}

function AlertItem({ alert, onAcknowledge, onMarkRead }) {
  const Icon = TYPE_ICONS[alert.type] || Bell
  const isUnread = alert.status === 'unread'

  return (
    <motion.div
      layout
      initial={{ opacity: 0, x: 20 }}
      animate={{ opacity: 1, x: 0 }}
      exit={{ opacity: 0, x: 20 }}
      className={cn(
        'relative flex gap-3 p-3 rounded-lg border cursor-pointer transition-all duration-150',
        'hover:border-white/[0.14] hover:bg-white/[0.03]',
        isUnread
          ? 'border-white/[0.10] bg-white/[0.03]'
          : 'border-white/[0.05] bg-transparent',
        alert.severity === 'critical' && isUnread && 'border-red-500/20 bg-red-500/5'
      )}
      onClick={() => onMarkRead(alert.id)}
    >
      {/* Unread indicator */}
      {isUnread && (
        <div className="absolute left-0 top-1/2 -translate-y-1/2 w-0.5 h-8 bg-primary-500 rounded-r-full" />
      )}

      {/* Icon */}
      <div className={cn(
        'flex-shrink-0 w-8 h-8 rounded-md flex items-center justify-center mt-0.5',
        alert.severity === 'critical' ? 'bg-red-500/15' :
        alert.severity === 'high'     ? 'bg-orange-500/15' :
        alert.severity === 'medium'   ? 'bg-amber-500/15' : 'bg-white/[0.06]'
      )}>
        <Icon size={14} className={
          alert.severity === 'critical' ? 'text-red-400' :
          alert.severity === 'high'     ? 'text-orange-400' :
          alert.severity === 'medium'   ? 'text-amber-400' : 'text-text-secondary'
        } />
      </div>

      {/* Content */}
      <div className="flex-1 min-w-0">
        <div className="flex items-start justify-between gap-2 mb-0.5">
          <p className={cn(
            'text-[12px] font-medium leading-tight',
            isUnread ? 'text-text-primary' : 'text-text-secondary'
          )}>
            {alert.title}
          </p>
          <SeverityBadge severity={alert.severity} className="flex-shrink-0" />
        </div>
        <p className="text-[11px] text-text-tertiary leading-snug line-clamp-2 mb-1">
          {alert.description}
        </p>
        <div className="flex items-center justify-between">
          <span className="text-[10px] font-mono text-text-tertiary">{alert.location}</span>
          <span className="text-[10px] text-text-tertiary">{formatRelativeTime(alert.timestamp)}</span>
        </div>
        {alert.aiRecommendation && (
          <div className="mt-1.5 flex items-center gap-1.5 text-[10px] text-cyan-400">
            <Brain size={10} />
            <span className="truncate">{alert.aiRecommendation}</span>
          </div>
        )}
      </div>
    </motion.div>
  )
}

export default function NotificationPanel() {
  const { alerts, unreadCount, markAlertRead, acknowledgeAlert, setNotificationPanelOpen } = useApp()
  const panelRef = useRef(null)

  // Close on outside click
  useEffect(() => {
    const handler = (e) => {
      if (panelRef.current && !panelRef.current.contains(e.target)) {
        setNotificationPanelOpen(false)
      }
    }
    document.addEventListener('mousedown', handler)
    return () => document.removeEventListener('mousedown', handler)
  }, [setNotificationPanelOpen])

  return (
    <motion.div
      ref={panelRef}
      initial={{ opacity: 0, x: '100%' }}
      animate={{ opacity: 1, x: 0 }}
      exit={{ opacity: 0, x: '100%' }}
      transition={{ duration: 0.25, ease: [0, 0, 0.2, 1] }}
      className="fixed top-0 right-0 bottom-0 w-[420px] z-50 flex flex-col bg-bg-overlay border-l border-white/[0.10] shadow-el-4"
    >
      {/* Header */}
      <div className="flex items-center justify-between px-4 py-4 border-b border-white/[0.08]">
        <div className="flex items-center gap-2">
          <Bell size={16} className="text-text-secondary" />
          <h2 className="text-sm font-semibold text-text-primary">Notifications</h2>
          {unreadCount > 0 && (
            <span className="bg-red-500 text-white text-[10px] font-bold px-1.5 py-0.5 rounded-full">
              {unreadCount}
            </span>
          )}
        </div>
        <div className="flex items-center gap-1">
          <Button variant="ghost" size="xs" icon={<Filter size={12} />}>Filter</Button>
          <Button variant="ghost" size="xs" icon={<CheckCheck size={12} />}>All read</Button>
          <button
            onClick={() => setNotificationPanelOpen(false)}
            className="w-7 h-7 rounded-md flex items-center justify-center text-text-tertiary hover:text-text-primary hover:bg-white/[0.06] transition-colors"
          >
            <X size={14} />
          </button>
        </div>
      </div>

      {/* Channel tabs */}
      <div className="flex gap-0 border-b border-white/[0.06]">
        {['All', 'AI Alerts', 'Operational', 'System'].map((tab, i) => (
          <button
            key={tab}
            className={cn(
              'flex-1 py-2 text-[11px] font-medium transition-colors border-b-2',
              i === 0
                ? 'text-primary-400 border-primary-500'
                : 'text-text-tertiary border-transparent hover:text-text-secondary'
            )}
          >
            {tab}
          </button>
        ))}
      </div>

      {/* Alert list */}
      <div className="flex-1 overflow-y-auto p-3 space-y-2">
        {alerts.map((alert) => (
          <AlertItem
            key={alert.id}
            alert={alert}
            onAcknowledge={acknowledgeAlert}
            onMarkRead={markAlertRead}
          />
        ))}
      </div>

      {/* Footer */}
      <div className="p-3 border-t border-white/[0.06]">
        <Button variant="outline" size="sm" fullWidth>
          View All Alerts
        </Button>
      </div>
    </motion.div>
  )
}

