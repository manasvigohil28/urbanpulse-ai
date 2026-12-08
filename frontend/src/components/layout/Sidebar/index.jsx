import { NavLink, useLocation } from 'react-router-dom'
import { motion, AnimatePresence } from 'framer-motion'
import { cn } from '@utils'
import { useApp } from '@context/AppContext'
import { NAV_ITEMS, NAV_BOTTOM_ITEMS } from '@config/routes'
import { useDashboard } from '../../../hooks/useDashboard'
import { useAIContext } from '../../../providers/AIProvider'

// =============================================
// SIDEBAR — Mission Control Navigation
// =============================================

function Logo({ expanded }) {
  return (
    <div className="flex items-center gap-3 px-4 h-[60px] border-b border-border-default overflow-hidden bg-bg-base/50 backdrop-blur-md relative">
      {/* Subtle top inner light */}
      <div className="absolute top-0 left-0 right-0 h-[1px] bg-gradient-to-r from-transparent via-white/10 to-transparent" />
      
      {/* Logomark */}
      <div className="relative flex-shrink-0 w-7 h-7 flex items-center justify-center">
        <svg width="24" height="24" viewBox="0 0 24 24" fill="none" className="absolute">
          <path
            d="M3 16 L6 16 L8 10 L10 18 L12 8 L14 17 L16 12 L19 15 L21 15"
            stroke="#00E5FF"
            strokeWidth="1.5"
            fill="none"
            strokeLinecap="round"
            strokeLinejoin="round"
            className="drop-shadow-[0_0_8px_rgba(0,229,255,0.5)]"
          />
        </svg>
      </div>

      <AnimatePresence>
        {expanded && (
          <motion.div
            initial={{ opacity: 0, x: -8 }}
            animate={{ opacity: 1, x: 0 }}
            exit={{ opacity: 0, x: -8 }}
            transition={{ duration: 0.18 }}
            className="flex-shrink-0 flex flex-col"
          >
            <div className="font-display font-medium text-[15px] text-text-primary tracking-wide">
              UrbanPulse
            </div>
            <div className="text-[9px] font-mono text-cyan-400 tracking-[0.2em] uppercase leading-none mt-0.5">
              Mission Control
            </div>
          </motion.div>
        )}
      </AnimatePresence>
    </div>
  )
}

function NavItem({ item, expanded }) {
  const Icon = item.icon
  const location = useLocation()
  const isActive = item.path === '/'
    ? location.pathname === '/'
    : location.pathname.startsWith(item.path)

  return (
    <NavLink
      to={item.path}
      title={!expanded ? item.label : undefined}
      className={cn(
        'group relative flex items-center gap-3 px-3 py-2 rounded mx-3 transition-all duration-200',
        'text-text-secondary hover:text-text-primary text-sm font-light',
        isActive
          ? 'bg-white/[0.04] text-white shadow-inner-light'
          : 'hover:bg-white/[0.02]',
        item.highlight && !isActive && 'hover:text-cyan-400'
      )}
    >
      {/* Active Indicator Glow */}
      {isActive && (
        <motion.div
          layoutId="sidebarActiveIndicator"
          className="absolute left-0 top-1/2 -translate-y-1/2 w-[2px] h-4 bg-cyan-400 shadow-[0_0_8px_rgba(0,229,255,0.8)]"
          transition={{ type: "spring", stiffness: 300, damping: 30 }}
        />
      )}

      {/* Icon */}
      <div className="relative flex-shrink-0 w-5 h-5 flex items-center justify-center">
        <Icon
          size={16}
          strokeWidth={isActive ? 2 : 1.5}
          className={cn(
            'transition-colors duration-200',
            isActive ? 'text-cyan-400 drop-shadow-[0_0_5px_rgba(0,229,255,0.5)]' : 'text-text-tertiary group-hover:text-text-secondary',
            item.highlight && 'text-purple-400'
          )}
        />
      </div>

      <AnimatePresence>
        {expanded && (
          <motion.div
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            exit={{ opacity: 0 }}
            transition={{ duration: 0.15 }}
            className="flex items-center justify-between flex-1 min-w-0"
          >
            <span className={cn('truncate tracking-wide', isActive && 'font-medium')}>{item.label}</span>
            {item.badge && (
              <span className="flex-shrink-0 ml-2 rounded bg-red-500/20 border border-red-500/30 text-red-400 text-[9px] font-mono px-1.5 py-0.5 leading-none drop-shadow-[0_0_4px_rgba(239,68,68,0.4)]">
                {item.badge}
              </span>
            )}
            {item.highlight && (
              <span className="flex-shrink-0 ml-2 text-[9px] font-mono tracking-wider text-purple-400 border border-purple-500/30 rounded px-1.5 py-0.5 leading-none">
                AI
              </span>
            )}
          </motion.div>
        )}
      </AnimatePresence>

      {!expanded && item.badge && (
        <div className="absolute top-1.5 right-1.5 w-1.5 h-1.5 rounded-full bg-red-500 shadow-[0_0_5px_rgba(239,68,68,0.8)]" />
      )}
    </NavLink>
  )
}

function SidebarDivider() {
  return <div className="mx-4 my-2 border-t border-white/[0.04]" />
}

function MissionStatusPanel({ expanded }) {
  const { data: dash } = useDashboard()
  const { systemHealth } = useAIContext()

  const running = systemHealth?.ai_engine === 'RUNNING'
  const health = dash?.city_health?.score ?? null
  const emergencyActive = (dash?.alerts || []).some(
    (a) => String(a.type).toLowerCase() === 'emergency'
  )

  if (!expanded) return null;
  return (
    <motion.div
      initial={{ opacity: 0 }}
      animate={{ opacity: 1 }}
      exit={{ opacity: 0 }}
      className="px-4 py-4 mt-auto border-t border-border-default/50 flex flex-col gap-3 bg-gradient-to-t from-bg-base/50 to-transparent"
    >
      <div className="text-[9px] font-mono text-text-tertiary uppercase tracking-[0.15em] mb-1">
        System Core
      </div>
      
      <div className="flex justify-between items-center group cursor-default">
        <span className="text-[11px] text-text-secondary font-mono uppercase tracking-wider group-hover:text-text-primary transition-colors">AI Status</span>
        <div className="flex items-center gap-1.5">
          <div className={cn(
            'w-1.5 h-1.5 rounded-full animate-pulse-slow',
            running ? 'bg-cyan-400 shadow-glow-cyan' : 'bg-amber-400'
          )} />
          <span className={cn('text-[11px] font-mono tracking-wider',
            running ? 'text-cyan-400' : 'text-amber-400')}>
            {systemHealth?.ai_engine || 'OFFLINE'}
          </span>
        </div>
      </div>
      
      <div className="flex justify-between items-center group cursor-default">
        <span className="text-[11px] text-text-secondary font-mono uppercase tracking-wider group-hover:text-text-primary transition-colors">Health</span>
        <span className={cn('text-[11px] font-mono',
          health == null ? 'text-text-tertiary'
            : health >= 80 ? 'text-emerald-400'
            : health >= 60 ? 'text-amber-400'
            : 'text-red-400')}>
          {health != null ? `${health}%` : '--'}
        </span>
      </div>
      
      <div className="flex justify-between items-center group cursor-default">
        <span className="text-[11px] text-text-secondary font-mono uppercase tracking-wider group-hover:text-text-primary transition-colors">Mission</span>
        <span className="text-[11px] font-mono text-text-primary tracking-wide">
          {dash?.mission_status || 'Standby'}
        </span>
      </div>
      
      <div className="flex justify-between items-center group cursor-default">
        <span className="text-[11px] text-text-secondary font-mono uppercase tracking-wider group-hover:text-text-primary transition-colors">Emergency</span>
        <span className={cn('text-[11px] font-mono',
          emergencyActive ? 'text-red-400' : 'text-text-tertiary')}>
          {emergencyActive ? '1 Active' : '0 Active'}
        </span>
      </div>
    </motion.div>
  )
}

export default function Sidebar() {
  const { sidebarExpanded, setSidebarExpanded } = useApp()

  return (
    <motion.aside
      animate={{ width: sidebarExpanded ? 240 : 64 }}
      transition={{ duration: 0.25, ease: [0.23, 1, 0.32, 1] }} // smooth apple-like ease
      className="fixed left-0 top-0 bottom-0 z-50 flex flex-col bg-bg-elevated border-r border-border-default overflow-hidden"
      onMouseEnter={() => setSidebarExpanded(true)}
      onMouseLeave={() => setSidebarExpanded(false)}
    >
      <Logo expanded={sidebarExpanded} />

      <nav className="flex-1 overflow-y-auto overflow-x-hidden py-4 scroll-hidden flex flex-col gap-1">
        {NAV_ITEMS.map((item) => (
          <NavItem key={item.id} item={item} expanded={sidebarExpanded} />
        ))}

        <SidebarDivider />

        {NAV_BOTTOM_ITEMS.map((item) => (
          <NavItem key={item.id} item={item} expanded={sidebarExpanded} />
        ))}
      </nav>

      <AnimatePresence>
        {sidebarExpanded ? (
          <MissionStatusPanel expanded={sidebarExpanded} />
        ) : (
          <div className="mt-auto py-4 flex justify-center border-t border-border-default/50">
             <div className="w-1.5 h-1.5 rounded-full bg-cyan-400 animate-pulse-slow shadow-glow-cyan" />
          </div>
        )}
      </AnimatePresence>
    </motion.aside>
  )
}
