import { motion } from 'framer-motion'
import { cn } from '@utils'

// =============================================
// CARD — Operational Panel Component
// =============================================

export function Card({ className, interactive, glass, accentColor, onClick, children, ...props }) {
  const Component = interactive ? motion.div : 'div'
  const motionProps = interactive ? {
    whileHover: { y: -1, transition: { duration: 0.2 } },
    whileTap:   { scale: 0.995 },
  } : {}

  return (
    <Component
      onClick={onClick}
      className={cn(
        'relative overflow-hidden rounded bg-bg-elevated border border-border-default/50',
        'shadow-el-1 backdrop-blur-sm',
        interactive && 'cursor-pointer hover:border-white/[0.15] hover:bg-bg-raised transition-all duration-300 hover:shadow-el-2',
        accentColor && 'border-t-2',
        className
      )}
      style={accentColor ? { borderTopColor: accentColor } : {}}
      {...motionProps}
      {...props}
    >
      {/* Subtle top inner light for depth */}
      <div className="absolute top-0 left-0 right-0 h-[1px] bg-gradient-to-r from-transparent via-white/5 to-transparent" />
      {/* Background subtle noise/gradient could go here if we wanted */}
      <div className="relative z-10">
        {children}
      </div>
    </Component>
  )
}

export function CardHeader({ title, subtitle, icon: Icon, action, className }) {
  return (
    <div className={cn('flex items-start justify-between px-4 pt-3 pb-2', className)}>
      <div className="flex items-center gap-2.5 min-w-0">
        {Icon && (
          <div className="flex-shrink-0 flex items-center justify-center text-cyan-400">
            <Icon size={14} className="drop-shadow-[0_0_5px_rgba(0,229,255,0.4)]" />
          </div>
        )}
        <div className="min-w-0 flex items-center gap-2">
          <h3 className="text-[11px] font-mono text-text-secondary uppercase tracking-[0.1em] truncate group-hover:text-cyan-400 transition-colors">
            {title}
          </h3>
          {subtitle && (
            <>
              <span className="text-border-emphasis">•</span>
              <p className="text-[10px] font-mono text-text-tertiary truncate">{subtitle}</p>
            </>
          )}
        </div>
      </div>
      {action && <div className="flex-shrink-0 ml-2">{action}</div>}
    </div>
  )
}

export function CardBody({ className, children }) {
  return (
    <div className={cn('px-4 pb-4', className)}>
      {children}
    </div>
  )
}

export function CardDivider() {
  return <div className="mx-4 border-t border-border-default/40" />
}

export function CardFooter({ className, children }) {
  return (
    <div className={cn('px-4 py-2 border-t border-border-default/40 bg-bg-base/20', className)}>
      {children}
    </div>
  )
}
