import { motion } from 'framer-motion'
import { cn } from '@utils'

// =============================================
// BUTTON — Operational Cyber-Minimalist Variants
// =============================================

const variants = {
  primary:   'bg-cyan-400 text-bg-base hover:bg-cyan-300 shadow-[inset_0_1px_0_rgba(255,255,255,0.6)] drop-shadow-[0_0_8px_rgba(0,229,255,0.4)]',
  secondary: 'bg-bg-elevated border border-border-default hover:bg-bg-raised hover:border-white/20 text-text-primary shadow-el-1',
  ghost:     'bg-transparent text-text-secondary hover:text-text-primary hover:bg-white/[0.04]',
  danger:    'bg-red-500 text-white hover:bg-red-400 shadow-[inset_0_1px_0_rgba(255,255,255,0.3)]',
  success:   'bg-emerald-500 text-white hover:bg-emerald-400 shadow-[inset_0_1px_0_rgba(255,255,255,0.3)]',
  ai:        'bg-purple-500/20 text-purple-400 border border-purple-500/40 hover:bg-purple-500/30 hover:shadow-[0_0_15px_rgba(139,92,246,0.4)] transition-all',
  outline:   'bg-transparent border border-border-emphasis text-text-secondary hover:text-text-primary hover:border-white/30 hover:bg-white/[0.02]',
}

const sizes = {
  xs: 'h-6 px-2 text-[10px] rounded-[3px] gap-1',
  sm: 'h-7 px-3 text-[11px] rounded gap-1.5',
  md: 'h-8 px-4 text-[12px] rounded gap-2',
  lg: 'h-10 px-5 text-[13px] rounded gap-2',
}

/**
 * Button component
 */
export function Button({
  variant = 'primary',
  size = 'md',
  icon,
  iconRight,
  loading,
  fullWidth,
  disabled,
  children,
  className,
  onClick,
  ...props
}) {
  const isDisabled = disabled || loading

  return (
    <motion.button
      whileHover={!isDisabled ? { y: -0.5 } : {}}
      whileTap={!isDisabled ? { scale: 0.98 } : {}}
      onClick={onClick}
      disabled={isDisabled}
      className={cn(
        'inline-flex items-center justify-center font-mono tracking-wide uppercase transition-all duration-200',
        'focus:outline-none focus-visible:ring-1 focus-visible:ring-cyan-400/50',
        'disabled:opacity-40 disabled:pointer-events-none',
        variants[variant],
        sizes[size],
        fullWidth && 'w-full',
        className
      )}
      {...props}
    >
      {loading ? (
        <Spinner size={size === 'xs' ? 10 : 12} />
      ) : icon ? (
        icon
      ) : null}
      {children && <span className="translate-y-[0.5px]">{children}</span>}
      {iconRight && !loading && iconRight}
    </motion.button>
  )
}

/**
 * Icon-only button
 */
export function IconButton({ icon, size = 'md', variant = 'ghost', className, ...props }) {
  const iconSizes = { xs: 'w-6 h-6', sm: 'w-7 h-7', md: 'w-8 h-8', lg: 'w-10 h-10' }

  return (
    <motion.button
      whileHover={{ scale: 1.05 }}
      whileTap={{ scale: 0.95 }}
      className={cn(
        'inline-flex items-center justify-center rounded transition-all duration-200',
        'focus:outline-none focus-visible:ring-1 focus-visible:ring-cyan-400/50',
        'disabled:opacity-40 disabled:pointer-events-none',
        variants[variant],
        iconSizes[size],
        className
      )}
      {...props}
    >
      {icon}
    </motion.button>
  )
}

/**
 * Loading spinner
 */
function Spinner({ size = 12 }) {
  return (
    <svg width={size} height={size} viewBox="0 0 24 24" fill="none" className="animate-spin">
      <circle cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="2.5" strokeOpacity="0.2" />
      <path d="M12 2a10 10 0 0 1 10 10" stroke="currentColor" strokeWidth="2.5" strokeLinecap="round" />
    </svg>
  )
}

export { Spinner }
