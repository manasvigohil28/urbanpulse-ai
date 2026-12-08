import { motion } from 'framer-motion'
import { useNavigate } from 'react-router-dom'
import { Home, ArrowLeft } from 'lucide-react'
import { Button } from '@components/common/Button'

// =============================================
// 404 NOT FOUND PAGE
// =============================================

export default function NotFound() {
  const navigate = useNavigate()

  return (
    <div className="min-h-screen bg-bg-base flex items-center justify-center bg-grid relative overflow-hidden">
      {/* Background glow */}
      <div className="absolute inset-0 flex items-center justify-center pointer-events-none">
        <div className="w-[600px] h-[600px] rounded-full bg-primary-500/5 blur-[120px]" />
      </div>

      <motion.div
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.5 }}
        className="flex flex-col items-center text-center z-10 px-6"
      >
        {/* City skyline illustration */}
        <div className="mb-8">
          <svg width="280" height="100" viewBox="0 0 280 100" fill="none" className="opacity-20">
            {/* City silhouette */}
            <path
              d="M0 80 L0 60 L20 60 L20 45 L35 45 L35 35 L50 35 L50 45 L65 45 L65 55 L80 55 L80 30 L95 30 L95 20 L110 20 L110 30 L125 30 L125 40 L140 40 L140 25 L155 25 L155 40 L170 40 L170 50 L185 50 L185 38 L200 38 L200 50 L215 50 L215 60 L230 60 L230 50 L245 50 L245 65 L260 65 L260 75 L280 75 L280 80Z"
              fill="white"
            />
          </svg>
        </div>

        {/* Error code */}
        <div className="text-[100px] font-display font-extrabold leading-none mb-4 text-gradient-blue">
          404
        </div>

        {/* Message */}
        <h1 className="text-heading-1 font-display font-bold text-text-primary mb-3">
          Page Not Found
        </h1>
        <p className="text-body-l text-text-secondary max-w-md mb-8 leading-relaxed">
          The route you're looking for isn't on the city map. Return to the Command Center to resume monitoring.
        </p>

        {/* Status indicator */}
        <div className="flex items-center gap-2 mb-8 bg-bg-elevated border border-white/[0.08] rounded-lg px-4 py-2">
          <div className="w-2 h-2 rounded-full bg-emerald-500 animate-pulse" />
          <span className="text-[12px] font-mono text-emerald-400">All systems operational</span>
          <span className="text-[12px] font-mono text-text-tertiary">Â· Command Center running</span>
        </div>

        {/* Actions */}
        <div className="flex gap-3">
          <Button
            variant="ghost"
            size="md"
            icon={<ArrowLeft size={15} />}
            onClick={() => navigate(-1)}
          >
            Go Back
          </Button>
          <Button
            variant="primary"
            size="md"
            icon={<Home size={15} />}
            onClick={() => navigate('/')}
          >
            Command Center
          </Button>
        </div>
      </motion.div>
    </div>
  )
}
