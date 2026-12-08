import { motion } from 'framer-motion'
import { cn } from '@utils'

// =============================================
// PAGE LOADER — Full-screen loading state
// =============================================

export function PageLoader({ message = 'Loading...' }) {
  return (
    <div className="flex-1 flex flex-col items-center justify-center h-full min-h-[300px] gap-6">
      {/* UrbanPulse AI logo + orbit animation */}
      <div className="relative w-16 h-16">
        {/* Center pulse */}
        <div className="absolute inset-0 flex items-center justify-center">
          <svg width="28" height="28" viewBox="0 0 32 32" fill="none">
            <path
              d="M2 17 L6 17 L8 11 L11 23 L14 8 L17 22 L20 15 L23 19 L26 14 L30 17"
              stroke="url(#loaderGrad)"
              strokeWidth="2.5"
              fill="none"
              strokeLinecap="round"
              strokeLinejoin="round"
            />
            <defs>
              <linearGradient id="loaderGrad" x1="2" y1="17" x2="30" y2="17" gradientUnits="userSpaceOnUse">
                <stop offset="0%" stopColor="#0072F5" />
                <stop offset="100%" stopColor="#22D3EE" />
              </linearGradient>
            </defs>
          </svg>
        </div>

        {/* Orbiting dots */}
        {[0, 1, 2].map((i) => (
          <motion.div
            key={i}
            className="absolute inset-0 flex items-start justify-center"
            animate={{ rotate: 360 }}
            transition={{
              duration: 1.8,
              ease: 'linear',
              repeat: Infinity,
              delay: i * 0.6,
            }}
          >
            <div
              className={cn(
                'w-2 h-2 rounded-full',
                i === 0 ? 'bg-primary-400' : i === 1 ? 'bg-cyan-400' : 'bg-violet-400'
              )}
              style={{ marginTop: '-4px' }}
            />
          </motion.div>
        ))}

        {/* Outer ring */}
        <div className="absolute inset-0 rounded-full border border-white/[0.08] animate-pulse-slow" />
      </div>

      {/* Message */}
      <div className="flex flex-col items-center gap-1">
        <motion.p
          animate={{ opacity: [0.5, 1, 0.5] }}
          transition={{ duration: 2, repeat: Infinity }}
          className="text-[13px] font-mono text-text-secondary"
        >
          {message}
        </motion.p>
        <p className="text-[11px] text-text-tertiary">UrbanPulse AI Platform</p>
      </div>
    </div>
  )
}

// =============================================
// SKELETON — Loading placeholder components
// =============================================

export function SkeletonBlock({ className }) {
  return (
    <div className={cn('skeleton rounded-md', className)} />
  )
}

export function SkeletonCard({ className }) {
  return (
    <div className={cn('bg-bg-elevated border border-white/[0.06] rounded-xl p-4 space-y-3', className)}>
      <div className="flex items-center gap-2">
        <SkeletonBlock className="w-7 h-7 rounded-md" />
        <div className="space-y-1.5 flex-1">
          <SkeletonBlock className="h-3 w-1/2" />
          <SkeletonBlock className="h-2.5 w-1/3" />
        </div>
      </div>
      <SkeletonBlock className="h-8 w-1/2" />
      <SkeletonBlock className="h-2 w-full" />
      <SkeletonBlock className="h-2 w-3/4" />
    </div>
  )
}

export function SkeletonChart({ className }) {
  return (
    <div className={cn('bg-bg-elevated border border-white/[0.06] rounded-xl p-4', className)}>
      <div className="space-y-2 mb-4">
        <SkeletonBlock className="h-3 w-1/3" />
        <SkeletonBlock className="h-2.5 w-1/4" />
      </div>
      <div className="flex items-end gap-2 h-32">
        {[65, 45, 80, 55, 70, 40, 90, 60, 75, 50].map((h, i) => (
          <SkeletonBlock
            key={i}
            className="flex-1 rounded-sm"
            style={{ height: `${h}%` }}
          />
        ))}
      </div>
    </div>
  )
}
