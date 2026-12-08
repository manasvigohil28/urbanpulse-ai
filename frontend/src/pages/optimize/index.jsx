import { motion } from 'framer-motion'
import {
  Zap, Gauge, Leaf, Waves, TrendingDown, ArrowRight, Activity,
} from 'lucide-react'
import { useOptimization } from '../../hooks/useOptimization'
import { Skeleton } from '../../components/common/Skeleton'

// =============================================
// PAGE: /optimize — Signal Optimization
// Live recommendations from the Phase 5 Optimization Engine.
// =============================================

const PHASE_COLOR = {
  northbound: 'bg-cyan-400',
  southbound: 'bg-emerald-400',
  eastbound: 'bg-amber-400',
  westbound: 'bg-fuchsia-400',
}

function StatTile({ icon: Icon, label, value, unit, tone = 'cyan' }) {
  return (
    <div className="flex-1 min-w-[160px] rounded-xl border border-white/[0.08] bg-bg-elevated px-5 py-4">
      <div className="flex items-center gap-2 mb-2">
        <Icon size={13} className={`text-${tone}-400`} />
        <span className="text-[10px] font-mono uppercase tracking-[0.15em] text-text-tertiary">
          {label}
        </span>
      </div>
      <div className="flex items-baseline gap-1">
        <span className="text-2xl font-semibold text-text-primary tabular-nums">{value}</span>
        {unit && <span className="text-xs text-text-tertiary">{unit}</span>}
      </div>
    </div>
  )
}

/** Proportional green/red split per approach, drawn from the optimized plan. */
function PhaseBar({ phase, cycle }) {
  const pct = cycle > 0 ? (phase.green_s / cycle) * 100 : 0
  return (
    <div className="flex items-center gap-3">
      <span className="w-24 text-[11px] font-mono uppercase tracking-wider text-text-tertiary">
        {phase.direction.replace('bound', '')}
      </span>
      <div className="flex-1 h-2.5 rounded-full bg-white/[0.06] overflow-hidden">
        <div
          className={`h-full rounded-full ${PHASE_COLOR[phase.direction] || 'bg-cyan-400'}`}
          style={{ width: `${pct}%` }}
        />
      </div>
      <span className="w-14 text-right text-[11px] font-mono text-text-secondary tabular-nums">
        {phase.green_s}s
      </span>
    </div>
  )
}

function RecommendationCard({ rec }) {
  const delta = rec.optimized_cycle_s - rec.current_cycle_s
  const trace = rec.decision_trace || {}

  return (
    <motion.div
      initial={{ opacity: 0, y: 12 }}
      animate={{ opacity: 1, y: 0 }}
      className="rounded-2xl border border-white/[0.08] bg-bg-surface overflow-hidden"
    >
      <div className="flex items-start justify-between px-6 py-4 border-b border-white/[0.06]">
        <div>
          <h3 className="text-base font-medium text-text-primary">{rec.intersection_name}</h3>
          <p className="text-[11px] font-mono uppercase tracking-wider text-text-tertiary mt-0.5">
            {rec.zone} · {rec.control_mode === 'ai' ? 'AI controlled' : 'Manual'}
          </p>
        </div>
        <div className="text-right">
          <div className="text-[10px] font-mono uppercase tracking-[0.15em] text-text-tertiary">
            Confidence
          </div>
          <div className="text-lg font-semibold text-cyan-400 tabular-nums">
            {Math.round((rec.confidence || 0) * 100)}%
          </div>
        </div>
      </div>

      <div className="px-6 py-5 grid grid-cols-1 lg:grid-cols-2 gap-6">
        <div>
          <div className="flex items-center gap-3 mb-4">
            <span className="text-[10px] font-mono uppercase tracking-[0.15em] text-text-tertiary">
              Cycle
            </span>
            <span className="text-sm font-mono text-text-secondary tabular-nums">
              {rec.current_cycle_s}s
            </span>
            <ArrowRight size={13} className="text-text-tertiary" />
            <span className="text-sm font-mono text-cyan-400 tabular-nums">
              {rec.optimized_cycle_s}s
            </span>
            {delta !== 0 && (
              <span
                className={`text-[11px] font-mono ${
                  delta < 0 ? 'text-emerald-400' : 'text-amber-400'
                }`}
              >
                {delta > 0 ? '+' : ''}
                {delta}s
              </span>
            )}
          </div>

          <div className="space-y-2.5">
            {(rec.signal_plan || []).map((p) => (
              <PhaseBar key={p.direction} phase={p} cycle={rec.optimized_cycle_s} />
            ))}
            {(rec.signal_plan || []).length === 0 && (
              <p className="text-xs text-text-tertiary">No phase plan yet.</p>
            )}
          </div>
        </div>

        <div>
          <div className="grid grid-cols-2 gap-3 mb-4">
            <div>
              <div className="text-[10px] font-mono uppercase tracking-[0.15em] text-text-tertiary mb-1">
                Delay
              </div>
              <div className="text-xl font-semibold text-emerald-400 tabular-nums">
                −{rec.delay_reduction_percent}%
              </div>
            </div>
            <div>
              <div className="text-[10px] font-mono uppercase tracking-[0.15em] text-text-tertiary mb-1">
                Throughput
              </div>
              <div className="text-xl font-semibold text-cyan-400 tabular-nums">
                +{rec.throughput_gain_percent}%
              </div>
            </div>
            <div>
              <div className="text-[10px] font-mono uppercase tracking-[0.15em] text-text-tertiary mb-1">
                Fuel saved
              </div>
              <div className="text-sm font-mono text-text-secondary tabular-nums">
                {rec.fuel_saved_liters} L
              </div>
            </div>
            <div>
              <div className="text-[10px] font-mono uppercase tracking-[0.15em] text-text-tertiary mb-1">
                CO₂ saved
              </div>
              <div className="text-sm font-mono text-text-secondary tabular-nums">
                {rec.co2_saved_kg} kg
              </div>
            </div>
          </div>

          {(trace.reasoning || []).length > 0 && (
            <div className="rounded-lg border border-white/[0.06] bg-bg-elevated px-4 py-3">
              <div className="text-[10px] font-mono uppercase tracking-[0.15em] text-text-tertiary mb-2">
                Why
              </div>
              <ul className="space-y-1.5">
                {trace.reasoning.slice(0, 4).map((r, i) => (
                  <li key={i} className="text-[12px] text-text-secondary leading-snug flex gap-2">
                    <span className="text-cyan-500/60 mt-0.5">▸</span>
                    <span>{r}</span>
                  </li>
                ))}
              </ul>
            </div>
          )}
        </div>
      </div>
    </motion.div>
  )
}

export default function Optimize() {
  const { data, isLoading, isError } = useOptimization()

  if (isLoading) {
    return (
      <div className="p-8 space-y-6">
        <Skeleton className="h-10 w-1/3" />
        <Skeleton className="h-24 w-full" />
        <Skeleton className="h-64 w-full" />
      </div>
    )
  }

  if (isError) {
    return (
      <div className="p-8 text-red-400">
        ⚠ Could not reach the Optimization Engine.
      </div>
    )
  }

  const recs = data?.recommendations || []

  return (
    <motion.div
      initial={{ opacity: 0 }}
      animate={{ opacity: 1 }}
      className="p-4 md:p-8 max-w-[1400px] mx-auto"
    >
      <div className="mb-8 pb-4 border-b border-border-default/50">
        <div className="flex items-center gap-2">
          <div className="w-1.5 h-1.5 rounded-full bg-cyan-400 animate-pulse" />
          <span className="text-[10px] font-mono text-cyan-400 tracking-[0.2em] uppercase">
            Signal Optimization Engine
          </span>
        </div>
        <h1 className="text-2xl font-medium text-text-primary mt-1 tracking-wide">
          Adaptive Signal Control
        </h1>
        <p className="text-sm text-text-secondary mt-1">
          Green-time allocation recomputed every cycle from live traffic pressure.
        </p>
      </div>

      <div className="flex flex-wrap gap-4 mb-8">
        <StatTile icon={Zap} label="Signals optimized" value={data?.signals_optimized ?? 0} />
        <StatTile icon={Activity} label="Manual" value={data?.signals_manual ?? 0} tone="amber" />
        <StatTile
          icon={TrendingDown}
          label="Avg delay cut"
          value={(data?.total_delay_reduction ?? 0).toFixed(1)}
          unit="%"
          tone="emerald"
        />
        <StatTile
          icon={Leaf}
          label="CO₂ saved"
          value={(data?.total_co2_saved_kg ?? 0).toFixed(1)}
          unit="kg"
          tone="emerald"
        />
        <StatTile
          icon={Gauge}
          label="Network efficiency"
          value={Math.round((data?.network_efficiency ?? 0) * 100)}
          unit="%"
        />
      </div>

      <div className="space-y-5">
        {recs.map((rec) => (
          <RecommendationCard key={rec.intersection_id} rec={rec} />
        ))}
        {recs.length === 0 && (
          <div className="flex flex-col items-center py-20 text-text-tertiary">
            <Waves size={40} className="mb-4 opacity-40" />
            <p className="text-sm">No optimization recommendations yet.</p>
          </div>
        )}
      </div>

      <p className="mt-8 text-[11px] text-text-tertiary leading-relaxed max-w-3xl">
        Fuel and CO₂ figures are model estimates derived from the optimizer's percentage
        improvements using standard idling-consumption assumptions — not measured savings.
      </p>
    </motion.div>
  )
}
