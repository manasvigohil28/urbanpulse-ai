import { motion } from 'framer-motion'
import { Camera, Grid2x2, Map as MapIcon, AlertTriangle, Search, Eye } from 'lucide-react'
import { useObserveData } from '@features/observe'
import { StatusIndicator, Tag } from '@components/common/Badge'
import { Button } from '@components/common/Button'
import { cn } from '@utils'

// =============================================
// CAMERA MONITORING PAGE
// =============================================

function CameraGrid({ cameras, columns }) {
  const handleFullScreen = (e) => {
    e.stopPropagation()
    const container = e.currentTarget.closest('.relative.aspect-video')
    if (container) {
      if (container.requestFullscreen) {
        container.requestFullscreen()
      } else if (container.webkitRequestFullscreen) {
        container.webkitRequestFullscreen()
      } else if (container.msRequestFullscreen) {
        container.msRequestFullscreen()
      }
    }
  }

  return (
    <div className={cn(
      'grid gap-3',
      columns === 2 ? 'grid-cols-2' :
      columns === 3 ? 'grid-cols-3' :
      columns === 4 ? 'grid-cols-2 md:grid-cols-4' : 'grid-cols-3'
    )}>
      {cameras.map((cam, i) => (
        <motion.div
          key={cam.id}
          initial={{ opacity: 0, scale: 0.96 }}
          animate={{ opacity: 1, scale: 1 }}
          transition={{ delay: i * 0.05 }}
          className={cn(
            'group relative rounded-xl border overflow-hidden cursor-pointer transition-all duration-200',
            cam.anomaly
              ? 'border-amber-500/40 shadow-glow-amber'
              : cam.status === 'offline'
                ? 'border-white/[0.06]'
                : 'border-white/[0.08] hover:border-white/[0.20]',
          )}
        >
          {/* Video area */}
          <div className="relative aspect-video bg-bg-base">
            {cam.status === 'offline' ? (
              <div className="flex flex-col items-center justify-center h-full gap-2">
                <Camera size={24} className="text-text-tertiary" />
                <span className="text-[10px] font-mono text-text-tertiary">FEED OFFLINE</span>
              </div>
            ) : (
              <>
                <div className="absolute inset-0 bg-gradient-to-br from-slate-800/60 to-slate-700/40" />
                <div className="absolute inset-0 bg-grid opacity-20" />
                {/* Simulated camera view elements */}
                <div className="absolute inset-0 flex items-center justify-center">
                  <div className="w-full h-full relative">
                    {/* Moving vehicle simulation lines */}
                    <div className="absolute inset-x-0 top-1/3 h-px bg-white/5" />
                    <div className="absolute inset-x-0 top-2/3 h-px bg-white/5" />
                    <div className="absolute inset-0 flex items-end justify-start pb-4 pl-4 pr-4 gap-1">
                      {/* Occupancy bars scaled by this camera's live lane density */}
                      {Array.from({ length: 10 }).map((_, j) => {
                        const base = (cam.density || 0) * 100
                        const wobble = ((cam.vehicleCount || 0) * (j + 3)) % 22
                        const h = Math.max(6, Math.min(96, base - 11 + wobble))
                        return (
                          <div
                            key={j}
                            className={cn(
                              'flex-1 rounded-sm',
                              cam.density > 0.75 ? 'bg-red-500/40'
                                : cam.density > 0.45 ? 'bg-amber-500/40'
                                : 'bg-primary-500/30'
                            )}
                            style={{ height: `${h}%` }}
                          />
                        )
                      })}
                    </div>
                  </div>
                </div>

                {/* AI detection overlay */}
                {cam.aiStatus === 'detecting' && (
                  <div className="absolute top-2 right-2 flex items-center gap-1 bg-black/60 rounded px-1.5 py-0.5">
                    <div className="w-1.5 h-1.5 rounded-full bg-cyan-500 animate-pulse" />
                    <span className="text-[9px] font-mono text-cyan-400">AI ACTIVE</span>
                  </div>
                )}

                {/* Vehicle count */}
                <div className="absolute top-2 left-2 flex flex-col gap-1">
                  <span className="bg-black/60 rounded px-1.5 py-0.5 text-[10px] font-mono text-white">
                    {cam.vehicleCount} veh
                  </span>
                  <span className="bg-black/60 rounded px-1.5 py-0.5 text-[10px] font-mono text-cyan-300">
                    {cam.speedKmh.toFixed(1)} km/h
                  </span>
                  <span className="bg-black/60 rounded px-1.5 py-0.5 text-[10px] font-mono text-amber-300">
                    Q {cam.queueMeters.toFixed(0)}m
                  </span>
                  <span className="bg-black/60 rounded px-1.5 py-0.5 text-[10px] font-mono text-text-secondary">
                    {(cam.density * 100).toFixed(0)}% dens
                  </span>
                </div>

                {/* Anomaly badge */}
                {cam.anomaly && (
                  <div className="absolute bottom-0 left-0 right-0 bg-amber-500/80 py-1 text-center">
                    <div className="flex items-center justify-center gap-1">
                      <AlertTriangle size={10} className="text-white" />
                      <span className="text-[9px] font-mono font-bold text-white uppercase">{cam.anomalyType || 'Anomaly Detected'}</span>
                    </div>
                  </div>
                )}

                {/* Hover overlay */}
                <div className="absolute inset-0 bg-black/50 opacity-0 group-hover:opacity-100 transition-opacity flex items-center justify-center">
                  <div className="flex gap-2">
                    <button
                      onClick={handleFullScreen}
                      className="flex items-center gap-1.5 bg-white/20 border border-white/30 rounded-lg px-3 py-2 text-[11px] text-white hover:bg-white/30 transition-colors"
                    >
                      <Eye size={12} />
                      Full Screen
                    </button>
                  </div>
                </div>
              </>
            )}
          </div>

          {/* Camera info */}
          <div className="px-3 py-2 bg-bg-elevated border-t border-white/[0.06]">
            <div className="flex items-center justify-between">
              <div className="min-w-0">
                <div className="text-[11px] font-semibold text-text-primary truncate">{cam.name}</div>
                <div className="flex items-center gap-1.5 mt-0.5">
                  <div className={cn(
                    'w-1.5 h-1.5 rounded-full flex-shrink-0',
                    cam.status === 'offline' ? 'bg-white/30' :
                    cam.anomaly ? 'bg-amber-500 animate-pulse' : 'bg-emerald-500'
                  )} />
                  <span className="text-[9px] font-mono text-text-tertiary">{cam.zone}</span>
                </div>
              </div>
              <span className={cn(
                'text-[9px] font-mono flex-shrink-0',
                cam.status === 'offline' ? 'text-text-tertiary' :
                cam.aiStatus === 'detecting' ? 'text-cyan-400' : 'text-emerald-400'
              )}>
                {cam.status === 'offline' ? 'OFFLINE' :
                 cam.aiStatus === 'detecting' ? 'AI ACTIVE' : 'ONLINE'}
              </span>
            </div>
          </div>
        </motion.div>
      ))}
    </div>
  )
}

export default function CameraMonitoring() {
  const {
    cameras,
    stats,
    loading,
    error,
    filteredCameras,
    gridSize,
    setGridSize,
    filter,
    setFilter,
  } = useObserveData()

  if (loading) {
    return (
      <div className="p-6 max-w-[1600px] mx-auto text-center font-mono text-text-secondary">
        Loading system state...
      </div>
    )
  }

  if (error) {
    return (
      <div className="p-6 max-w-[1600px] mx-auto text-center font-mono text-red-400 border border-red-500/20 bg-red-500/5 rounded-xl">
        Error: {error}
      </div>
    )
  }

  return (
    <div className="p-6 max-w-[1600px] mx-auto">
      {/* Header */}
      <div className="flex items-center justify-between mb-6">
        <div>
          <h1 className="text-heading-1 font-display font-bold text-text-primary">
            Camera Monitoring Center
          </h1>
          <p className="text-body-m text-text-secondary mt-1">
            {stats?.online || 0} online · {stats?.anomalies || 0} anomalies detected · AI Vision Active
          </p>
        </div>
        <div className="flex items-center gap-2">
          {/* Grid size selector */}
          <div className="flex items-center gap-1 bg-bg-elevated border border-white/[0.08] rounded-lg p-1">
            {[2, 3, 4].map(n => (
              <button
                key={n}
                onClick={() => setGridSize(n)}
                className={cn(
                  'w-8 h-7 rounded-md text-[11px] font-mono transition-colors',
                  gridSize === n ? 'bg-primary-500/20 text-primary-400' : 'text-text-tertiary hover:text-text-secondary'
                )}
              >
                {n}×{n}
              </button>
            ))}
          </div>
          <Button variant="outline" size="sm" icon={<Search size={12} />}>Search</Button>
        </div>
      </div>

      {/* Stats bar */}
      <div className="grid grid-cols-4 gap-3 mb-5">
        {[
          { label: 'Total Cameras', value: stats?.total || 0, color: 'text-text-primary' },
          { label: 'Online', value: stats?.online || 0, color: 'text-emerald-400' },
          { label: 'AI Detecting', value: stats?.detecting || 0, color: 'text-cyan-400' },
          { label: 'Anomalies', value: stats?.anomalies || 0, color: 'text-amber-400' },
        ].map((s, i) => (
          <div key={i} className="bg-bg-elevated border border-white/[0.08] rounded-xl px-4 py-3 flex items-center justify-between">
            <span className="text-[11px] text-text-tertiary">{s.label}</span>
            <span className={cn('text-xl font-display font-bold mono-num', s.color)}>{s.value}</span>
          </div>
        ))}
      </div>

      {/* Filters */}
      <div className="flex gap-2 mb-4">
        {[
          { key: 'all', label: 'All Cameras' },
          { key: 'online', label: 'Online' },
          { key: 'anomaly', label: '⚠ Anomaly' },
          { key: 'offline', label: 'Offline' },
        ].map((f) => (
          <button
            key={f.key}
            onClick={() => setFilter(f.key)}
            className={cn(
              'text-[11px] font-medium px-3 py-1.5 rounded-md border transition-all',
              filter === f.key
                ? 'bg-primary-500/15 text-primary-400 border-primary-500/25'
                : 'bg-transparent text-text-tertiary border-white/[0.08] hover:border-white/20 hover:text-text-secondary'
            )}
          >
            {f.label} {f.key === 'all' ? `(${stats?.total || 0})` : f.key === 'anomaly' ? `(${stats?.anomalies || 0})` : ''}
          </button>
        ))}
      </div>

      {/* Camera grid */}
      <CameraGrid cameras={filteredCameras} columns={gridSize} />
    </div>
  )
}

