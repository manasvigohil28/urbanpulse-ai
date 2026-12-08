import { motion } from 'framer-motion'
import { Leaf, TrendingDown, Wind, Droplets, AlertCircle, Download, TreePine } from 'lucide-react'
import {
  AreaChart, Area, BarChart, Bar, LineChart, Line,
  ResponsiveContainer, XAxis, YAxis, CartesianGrid, Tooltip, Legend, PieChart, Pie, Cell
} from 'recharts'
import { useSustainabilityData } from '@features/measure'
import { Button } from '@components/common/Button'
import { cn } from '@utils'

// =============================================
// SUSTAINABILITY PAGE
// =============================================

function EmissionGauge({ current, target }) {
  const pct = Math.min((current / target) * 100, 100)
  const remaining = target - current
  const isGood = remaining > 0

  return (
    <div className="flex flex-col items-center gap-3">
      <div className="relative w-32 h-32">
        <svg width="128" height="128" viewBox="0 0 128 128">
          {/* Background track */}
          <circle cx="64" cy="64" r="52" stroke="rgba(255,255,255,0.06)" strokeWidth="10" fill="none" />
          {/* Progress */}
          <circle
            cx="64" cy="64" r="52"
            stroke={isGood ? '#10B981' : '#EF4444'}
            strokeWidth="10"
            fill="none"
            strokeDasharray={`${2 * Math.PI * 52}`}
            strokeDashoffset={`${2 * Math.PI * 52 * (1 - pct / 100)}`}
            strokeLinecap="round"
            transform="rotate(-90 64 64)"
            style={{ filter: `drop-shadow(0 0 8px ${isGood ? '#10B98166' : '#EF444466'})` }}
          />
        </svg>
        <div className="absolute inset-0 flex flex-col items-center justify-center">
          <div className={cn('text-2xl font-display font-bold mono-num', isGood ? 'text-emerald-400' : 'text-red-400')}>
            {current}t
          </div>
          <div className="text-[9px] font-mono text-text-tertiary">of {target}t limit</div>
        </div>
      </div>
      <div className={cn('text-[12px] font-mono font-medium', isGood ? 'text-emerald-400' : 'text-red-400')}>
        {isGood ? `${remaining.toFixed(1)}t remaining budget` : `${Math.abs(remaining).toFixed(1)}t over target`}
      </div>
    </div>
  )
}

export default function Sustainability() {
  const {
    metrics,
    hourlyData,
    weeklyData,
    attribution,
    complianceStatus,
    loading,
    error,
  } = useSustainabilityData()

  if (loading) {
    return (
      <div className="p-6 max-w-[1600px] mx-auto text-center font-mono text-text-secondary">
        Loading sustainability center...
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

  const POLLUTANT_DATA = [
    { name: 'CO₂', value: metrics?.co2_today_tonnes || 0, color: '#EF4444', unit: 't/day' },
    { name: 'NOₓ', value: 8.4,  color: '#F97316', unit: 'kg/day' },
    { name: 'PM2.5', value: metrics?.pm25_ugm3 || 68, color: '#FBBF24', unit: 'µg/m³' },
    { name: 'PM10',  value: 112, color: '#A78BFA', unit: 'µg/m³' },
  ]

  const totalAvoided = attribution.reduce((acc, curr) => acc + curr.saved, 0)

  return (
    <div className="p-6 max-w-[1600px] mx-auto">
      {/* Header */}
      <div className="flex items-center justify-between mb-6">
        <div>
          <h1 className="text-heading-1 font-display font-bold text-text-primary">Sustainability Dashboard</h1>
          <span className="inline-flex items-center gap-1.5 mt-2 px-2 py-0.5 rounded bg-amber-500/10 border border-amber-500/25 text-amber-400 text-[10px] font-mono uppercase tracking-wider">
            Sample data - not yet wired to the AI engine
          </span>
          <p className="text-body-m text-text-secondary mt-1">
            Real-time emissions tracking · Signal-to-carbon attribution · Compliance reporting
          </p>
        </div>
        <div className="flex gap-2">
          <Button variant="outline" size="sm" icon={<Download size={13} />}>Export Report</Button>
          <Button variant="primary" size="sm" icon={<Leaf size={13} />}>ESG Report</Button>
        </div>
      </div>

      {/* Top stat cards */}
      <div className="grid grid-cols-2 md:grid-cols-4 gap-4 mb-6">
        {[
          { label: 'CO₂ Today', value: `${metrics?.co2_today_tonnes || 0}t`, delta: '-12% vs yesterday', positive: true, icon: Wind, color: 'text-red-400', bg: 'bg-red-500/10' },
          { label: 'CO₂ Avoided', value: `${metrics?.co2_avoided_tonnes || 0}t`, delta: 'By AI optimization', positive: true, icon: Leaf, color: 'text-emerald-400', bg: 'bg-emerald-500/10' },
          { label: 'Trees Equivalent', value: String(metrics?.trees_equivalent || 0), delta: 'CO₂ offset today', positive: true, icon: TreePine, color: 'text-green-400', bg: 'bg-green-500/10' },
          { label: 'Weekly Reduction', value: `${metrics?.weekly_reduction_pct || 0}%`, delta: 'vs monthly baseline', positive: true, icon: TrendingDown, color: 'text-cyan-400', bg: 'bg-cyan-500/10' },
        ].map((s, i) => {
          const Icon = s.icon
          return (
            <motion.div
              key={i}
              initial={{ opacity: 0, y: 12 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ delay: i * 0.08 }}
              className="bg-bg-elevated border border-white/[0.08] rounded-xl p-4"
            >
              <div className="flex items-center justify-between mb-3">
                <span className="text-[11px] text-text-tertiary uppercase tracking-wider">{s.label}</span>
                <div className={cn('w-7 h-7 rounded-md flex items-center justify-center', s.bg)}>
                  <Icon size={13} className={s.color} />
                </div>
              </div>
              <div className={cn('text-2xl font-display font-bold mono-num', s.color)}>{s.value}</div>
              <div className={cn('text-[11px] font-mono mt-1', s.positive ? 'text-emerald-400' : 'text-red-400')}>{s.delta}</div>
            </motion.div>
          )
        })}
      </div>

      {/* Main charts */}
      <div className="grid grid-cols-12 gap-5 mb-5">
        {/* Daily emission gauge */}
        <div className="col-span-12 md:col-span-4 bg-bg-elevated border border-white/[0.08] rounded-xl p-5 flex flex-col items-center">
          <div className="text-[13px] font-semibold text-text-primary mb-4 self-start">Daily CO₂ Budget</div>
          <EmissionGauge current={metrics?.co2_today_tonnes || 0} target={metrics?.co2_target_tonnes || 55} />
          <div className="w-full mt-4 space-y-2">
            {POLLUTANT_DATA.map((p) => (
              <div key={p.name} className="flex items-center justify-between">
                <div className="flex items-center gap-2">
                  <div className="w-2 h-2 rounded-full" style={{ background: p.color }} />
                  <span className="text-[11px] text-text-secondary">{p.name}</span>
                </div>
                <span className="text-[11px] font-mono" style={{ color: p.color }}>
                  {p.value} {p.unit}
                </span>
              </div>
            ))}
          </div>
        </div>

        {/* Weekly trend */}
        <div className="col-span-12 md:col-span-8 bg-bg-elevated border border-white/[0.08] rounded-xl p-5">
          <div className="text-[13px] font-semibold text-text-primary mb-4">Weekly Emission Trend</div>
          <ResponsiveContainer width="100%" height={220}>
            <BarChart data={weeklyData} margin={{ top: 5, right: 8, left: -25, bottom: 0 }}>
              <CartesianGrid strokeDasharray="3 3" stroke="rgba(255,255,255,0.04)" vertical={false} />
              <XAxis dataKey="day" tick={{ fill: '#8B91B5', fontSize: 10, fontFamily: 'IBM Plex Mono' }} axisLine={false} tickLine={false} />
              <YAxis tick={{ fill: '#545880', fontSize: 10, fontFamily: 'IBM Plex Mono' }} axisLine={false} tickLine={false} />
              <Tooltip contentStyle={{ background: '#1C2030', border: '1px solid rgba(255,255,255,0.10)', borderRadius: 8, fontSize: 10, color: '#F0F2FF' }} />
              <Legend wrapperStyle={{ fontSize: 10, color: '#8B91B5' }} />
              <Bar dataKey="co2"     name="CO₂ Emitted (t)" fill="#EF4444" fillOpacity={0.7} radius={[3,3,0,0]} />
              <Bar dataKey="avoided" name="CO₂ Avoided (t)" fill="#10B981" fillOpacity={0.7} radius={[3,3,0,0]} />
            </BarChart>
          </ResponsiveContainer>
        </div>
      </div>

      {/* Attribution waterfall */}
      <div className="bg-bg-elevated border border-white/[0.08] rounded-xl p-5">
        <div className="flex items-center justify-between mb-4">
          <div>
            <div className="text-[13px] font-semibold text-text-primary">Signal-to-Emission Attribution</div>
            <div className="text-[11px] text-text-tertiary mt-0.5">Which AI interventions prevented CO₂ today</div>
          </div>
          <div className="flex items-center gap-2 text-[12px] font-mono text-emerald-400 bg-emerald-500/10 border border-emerald-500/20 rounded-lg px-3 py-1.5">
            <Leaf size={12} />
            Total avoided: {totalAvoided.toFixed(1)} t CO₂
          </div>
        </div>
        <ResponsiveContainer width="100%" height={160}>
          <BarChart data={attribution} layout="vertical" margin={{ left: 20, right: 40, top: 0, bottom: 0 }}>
            <XAxis type="number" tick={{ fill: '#545880', fontSize: 10 }} axisLine={false} tickLine={false} unit=" t" />
            <YAxis dataKey="action" type="category" tick={{ fill: '#8B91B5', fontSize: 10 }} axisLine={false} tickLine={false} width={140} />
            <Tooltip contentStyle={{ background: '#1C2030', border: '1px solid rgba(255,255,255,0.10)', borderRadius: 8, fontSize: 10, color: '#F0F2FF' }} formatter={(v) => [`${v} t CO₂`, 'Avoided']} />
            <Bar dataKey="saved" fill="#10B981" fillOpacity={0.7} radius={[0,4,4,0]} name="CO₂ Avoided (t)" />
          </BarChart>
        </ResponsiveContainer>
      </div>
    </div>
  )
}

