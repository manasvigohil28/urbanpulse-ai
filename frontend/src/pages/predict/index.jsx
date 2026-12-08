import { motion } from 'framer-motion'
import { Activity, TrendingDown, Map, BarChart3, Filter, Download } from 'lucide-react'
import {
  AreaChart, Area, BarChart, Bar, ResponsiveContainer,
  XAxis, YAxis, CartesianGrid, Tooltip, Legend
} from 'recharts'
import { LOSBadge, SeverityBadge, Tag } from '@components/common/Badge'
import { Button } from '@components/common/Button'
import { usePredictData } from '@features/predict'
import LiveCityMap from '@components/maps/CityMap'

// =============================================
// TRAFFIC INTELLIGENCE PAGE
// =============================================

const CORRIDOR_DATA = [
  { name: 'WEH N-Bound',   current: 18, baseline: 8,  savedMin: 3.2 },
  { name: 'Bandra-Worli',  current: 12, baseline: 5,  savedMin: 2.1 },
  { name: 'Eastern Frwy',  current: 6,  baseline: 4,  savedMin: 0.8 },
  { name: 'LBS Marg',      current: 9,  baseline: 6,  savedMin: 1.5 },
  { name: 'NH-48',         current: 22, baseline: 10, savedMin: 4.8 },
]

function PageHeader() {
  return (
    <div className="flex items-center justify-between mb-6">
      <div>
        <h1 className="text-heading-1 font-display font-bold text-text-primary">
          Traffic Intelligence
        </h1>
        <p className="text-body-m text-text-secondary mt-1">
          Live network analysis · AI-powered insights · Real-time LOS monitoring
        </p>
      </div>
      <div className="flex items-center gap-2">
        <Button variant="outline" size="sm" icon={<Filter size={13} />}>Filter</Button>
        <Button variant="outline" size="sm" icon={<Download size={13} />}>Export</Button>
        <Button variant="primary" size="sm" icon={<Activity size={13} />}>Run Analysis</Button>
      </div>
    </div>
  )
}

export default function TrafficIntelligence() {
  const {
    predictions,
    trafficVolume,
    intersections,
    losDistribution,
    loading,
    error,
  } = usePredictData()

  if (loading) {
    return (
      <div className="p-6 max-w-[1600px] mx-auto text-center font-mono text-text-secondary">
        Loading prediction state...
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
      <PageHeader />

      {/* Summary KPI row */}
      <div className="grid grid-cols-4 gap-4 mb-6">
        {[
          { label: 'Network Avg Speed', value: '28.4 km/h', delta: '+3.1', positive: true, color: 'text-emerald-400' },
          { label: 'Congestion Index',  value: '34.2%',     delta: '-8.3%', positive: true, color: 'text-primary-400' },
          { label: 'Total Delay',       value: '4,218 min', delta: '+12%',  positive: false, color: 'text-amber-400' },
          { label: 'LOS F Zones',       value: '29',        delta: '-2',    positive: true, color: 'text-red-400' },
        ].map((kpi, i) => (
          <motion.div
            key={i}
            initial={{ opacity: 0, y: 12 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: i * 0.08 }}
            className="bg-bg-elevated border border-white/[0.08] rounded-xl p-4"
          >
            <div className="text-[11px] text-text-tertiary uppercase tracking-wider mb-2">{kpi.label}</div>
            <div className={`text-2xl font-display font-bold mono-num ${kpi.color}`}>{kpi.value}</div>
            <div className={`text-[11px] font-mono mt-1 ${kpi.positive ? 'text-emerald-400' : 'text-red-400'}`}>
              {kpi.delta} vs yesterday
            </div>
          </motion.div>
        ))}
      </div>

      {/* Main content: Map + Charts */}
      <div className="grid grid-cols-12 gap-4 mb-6">
        <div className="col-span-12 lg:col-span-7">
          <LiveCityMap className="h-[420px]" />
        </div>

        <div className="col-span-12 lg:col-span-5 space-y-4">
          {/* Corridor delay chart */}
          <div className="bg-bg-elevated border border-white/[0.08] rounded-xl p-4 h-[200px]">
            <div className="text-[13px] font-semibold text-text-primary mb-3">Corridor Delay — Current vs Baseline</div>
            <ResponsiveContainer width="100%" height="75%">
              <BarChart data={CORRIDOR_DATA} layout="vertical" margin={{ left: 0, right: 12, top: 0, bottom: 0 }}>
                <XAxis type="number" tick={{ fill: '#545880', fontSize: 9, fontFamily: 'IBM Plex Mono' }} axisLine={false} tickLine={false} />
                <YAxis dataKey="name" type="category" tick={{ fill: '#8B91B5', fontSize: 9, fontFamily: 'IBM Plex Mono' }} axisLine={false} tickLine={false} width={80} />
                <Tooltip contentStyle={{ background: '#1C2030', border: '1px solid rgba(255,255,255,0.10)', borderRadius: 8, fontSize: 10, fontFamily: 'IBM Plex Mono', color: '#F0F2FF' }} />
                <Bar dataKey="baseline" fill="#2A2D3E" radius={[0,3,3,0]} name="Baseline (min)" />
                <Bar dataKey="current"  fill="#F97316" radius={[0,3,3,0]} fillOpacity={0.8} name="Current (min)" />
              </BarChart>
            </ResponsiveContainer>
          </div>

          {/* Traffic volume trend */}
          <div className="bg-bg-elevated border border-white/[0.08] rounded-xl p-4 h-[200px]">
            <div className="text-[13px] font-semibold text-text-primary mb-3">Volume Trend — Today</div>
            <ResponsiveContainer width="100%" height="75%">
              <AreaChart data={trafficVolume} margin={{ top: 0, right: 8, left: -25, bottom: 0 }}>
                <defs>
                  <linearGradient id="areaGrad2" x1="0" y1="0" x2="0" y2="1">
                    <stop offset="5%"  stopColor="#0072F5" stopOpacity={0.3} />
                    <stop offset="95%" stopColor="#0072F5" stopOpacity={0} />
                  </linearGradient>
                </defs>
                <CartesianGrid strokeDasharray="3 3" stroke="rgba(255,255,255,0.04)" vertical={false} />
                <XAxis dataKey="time" tick={{ fill: '#545880', fontSize: 9 }} axisLine={false} tickLine={false} interval={3} />
                <YAxis tick={{ fill: '#545880', fontSize: 9 }} axisLine={false} tickLine={false} tickFormatter={v => v >= 1000 ? `${(v/1000).toFixed(0)}k` : v} />
                <Tooltip contentStyle={{ background: '#1C2030', border: '1px solid rgba(255,255,255,0.10)', borderRadius: 8, fontSize: 10, color: '#F0F2FF' }} />
                <Area type="monotone" dataKey="vehicles" stroke="#0072F5" strokeWidth={2} fill="url(#areaGrad2)" dot={false} />
              </AreaChart>
            </ResponsiveContainer>
          </div>
        </div>
      </div>

      {/* Intersection performance table */}
      <div className="bg-bg-elevated border border-white/[0.08] rounded-xl overflow-hidden">
        <div className="flex items-center justify-between px-6 py-4 border-b border-white/[0.06]">
          <div>
            <div className="text-[14px] font-semibold text-text-primary">Intersection Performance</div>
            <div className="text-[11px] text-text-tertiary mt-0.5">All {intersections.length}+ monitored intersections</div>
          </div>
          <div className="flex gap-2">
            {['All', 'LOS D+', 'AI Active', 'Manual'].map((f, i) => (
              <button
                key={f}
                className={`text-[11px] px-3 py-1.5 rounded-md border transition-colors ${
                  i === 0
                    ? 'bg-primary-500/15 text-primary-400 border-primary-500/25'
                    : 'bg-transparent text-text-tertiary border-white/[0.08] hover:border-white/[0.14] hover:text-text-secondary'
                }`}
              >
                {f}
              </button>
            ))}
          </div>
        </div>
        <div className="overflow-x-auto">
          <table className="w-full">
            <thead>
              <tr className="border-b border-white/[0.04]">
                {['Rank', 'Intersection', 'Zone', 'LOS Grade', 'Avg Delay', 'AI Control', 'Last Optimized', 'Trend'].map(h => (
                  <th key={h} className="px-5 py-3 text-left text-[10px] font-mono text-text-tertiary uppercase tracking-wider">
                    {h}
                  </th>
                ))}
              </tr>
            </thead>
            <tbody className="divide-y divide-white/[0.03]">
              {intersections.map((row, i) => (
                <motion.tr
                  key={row.rank}
                  initial={{ opacity: 0 }}
                  animate={{ opacity: 1 }}
                  transition={{ delay: i * 0.06 }}
                  className="hover:bg-white/[0.025] transition-colors cursor-pointer"
                >
                  <td className="px-5 py-3.5 text-[12px] font-mono text-text-tertiary">{row.rank}</td>
                  <td className="px-5 py-3.5 text-[13px] font-medium text-text-primary">{row.name}</td>
                  <td className="px-5 py-3.5 text-[11px] font-mono text-text-tertiary">{row.zone}</td>
                  <td className="px-5 py-3.5"><LOSBadge grade={row.los} showLabel /></td>
                  <td className="px-5 py-3.5 text-[12px] font-mono text-red-400">{row.delay}</td>
                  <td className="px-5 py-3.5">
                    {row.ai
                      ? <span className="text-[10px] font-mono text-cyan-400">● Active</span>
                      : <span className="text-[10px] font-mono text-text-tertiary">Manual</span>
                    }
                  </td>
                  <td className="px-5 py-3.5 text-[11px] font-mono text-text-tertiary">
                    {row.ai ? '3 min ago' : '—'}
                  </td>
                  <td className="px-5 py-3.5">
                    <TrendingDown size={14} className={row.los === 'F' || row.los === 'E' ? 'text-red-400' : 'text-amber-400'} />
                  </td>
                </motion.tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  )
}
