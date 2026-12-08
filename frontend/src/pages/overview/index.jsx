import { motion } from 'framer-motion'
import { Activity, Car, Leaf, Clock, ArrowRight } from 'lucide-react'
import LiveCityMap from '@components/maps/CityMap'
import { AIActivityFeed } from '@components/dashboard/AIActivityFeed'
import { MissionTimeline } from '@components/dashboard/MissionTimeline'
import { OperationalPanel } from '@components/dashboard/OperationalPanel'
import { KPICard } from '@components/dashboard/KPICard'
import useInterval from '@hooks/useInterval'
import { useState } from 'react'

// =============================================
// DASHBOARD PAGE — Mission Control
// =============================================

import { useDashboard } from '../../hooks/useDashboard'

function LiveTelemetry() {
  const { data, isLoading } = useDashboard();

  if (isLoading) {
    return <div className="text-slate-500 text-sm animate-pulse">Connecting to Engine...</div>;
  }

  // The dashboard endpoint returns kpis as a list of KPIMetric objects.
  const kpis = data?.kpis || [];
  const ICONS = { vehicles: Car, 'avg-speed': Activity, critical: Clock, 'ai-latency': Clock, 'ai-fps': Activity };
  const COLORS = { vehicles: 'cyan', 'avg-speed': 'emerald', critical: 'amber', 'ai-latency': 'purple', 'ai-fps': 'cyan' };

  if (kpis.length === 0) {
    return <div className="text-slate-500 text-sm">Engine warming up — no telemetry yet.</div>;
  }

  return (
    <div className="flex flex-col gap-2">
      {kpis.map((k) => (
        <KPICard
          key={k.id}
          title={k.label}
          value={k.value}
          unit={k.unit ? ` ${k.unit}` : ''}
          trend={k.delta || 0}
          trendLabel={k.delta_label || 'live'}
          icon={ICONS[k.id] || Activity}
          color={COLORS[k.id] || 'cyan'}
        />
      ))}
    </div>
  )
}

function PriorityAction() {
  const { data } = useDashboard();
  const rec = (data?.signal_recommendations || [])[0];
  const impact = (data?.alerts || [])[0]?.decision_trace?.expected_impact;

  const pct = (v) => (typeof v === 'string' ? parseFloat(v.replace('%', '')) || 0 : v || 0);

  return (
    <OperationalPanel
      title="PRIORITY ACTION"
      actionName={rec?.action || 'Awaiting AI recommendation'}
      actionValue={rec ? rec.intersection : '—'}
      impacts={[
        { label: 'Wait Time', value: pct(impact?.delay_reduction), unit: '%' },
        { label: 'CO₂', value: pct(impact?.co2_saved), unit: '%' },
        { label: 'Vehicles', value: impact?.vehicles_affected || 0, unit: '' },
      ]}
    />
  )
}

export default function OverviewPage() {
  return (
    <motion.div
      initial={{ opacity: 0 }}
      animate={{ opacity: 1 }}
      className="flex flex-col h-full overflow-hidden p-3 gap-3 bg-bg-base relative"
    >
      {/* Top Main Grid */}
      <div className="flex-1 flex gap-3 min-h-0">
        
        {/* LEFT COLUMN: Telemetry & Actions */}
        <div className="w-[280px] xl:w-[320px] flex flex-col gap-3 shrink-0 overflow-y-auto scroll-hidden">
          {/* Mission Telemetry */}
          <div className="flex items-center gap-2 mb-1">
            <div className="w-1.5 h-1.5 rounded-full bg-purple-400 animate-pulse-slow shadow-glow-purple" />
            <h2 className="text-[10px] font-mono text-purple-400 uppercase tracking-widest">Live Telemetry</h2>
          </div>
          <LiveTelemetry />
          
          <div className="flex items-center gap-2 mt-2 mb-1">
            <div className="w-1.5 h-1.5 rounded-full bg-cyan-400 animate-pulse-slow shadow-glow-cyan" />
            <h2 className="text-[10px] font-mono text-cyan-400 uppercase tracking-widest">AI Directives</h2>
          </div>
          <PriorityAction />
        </div>

        {/* CENTER COLUMN: The Heart (Map) */}
        <div className="flex-1 min-w-0 relative rounded border border-border-default/50 overflow-hidden shadow-el-2">
          <LiveCityMap className="h-full border-none rounded-none" />
        </div>

        {/* RIGHT COLUMN: AI Activity */}
        <div className="w-[300px] xl:w-[340px] shrink-0">
          <AIActivityFeed />
        </div>
      </div>

      {/* BOTTOM ROW: Mission Timeline */}
      <MissionTimeline className="shrink-0" />
    </motion.div>
  )
}
