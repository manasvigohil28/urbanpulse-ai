import { motion } from 'framer-motion'
import { Activity, Car, Leaf, Clock, ArrowRight } from 'lucide-react'
import LiveCityMap from '@components/maps/CityMap'
import { AIActivityFeed } from '@components/dashboard/AIActivityFeed'
import { MissionTimeline } from '@components/dashboard/MissionTimeline'
import { OperationalPanel } from '@components/dashboard/OperationalPanel'
import { KPICard } from '@components/dashboard/KPICard'
import useInterval from '@hooks/useInterval'
import { useState } from 'react'
import { KPI_METRICS } from '@data/dashboard'

// =============================================
// DASHBOARD PAGE — Mission Control
// =============================================

import { useDashboard } from '../../hooks/useDashboard'

function LiveTelemetry() {
  const { data, isLoading } = useDashboard();

  if (isLoading) {
    return <div className="text-slate-500 text-sm animate-pulse">Connecting to Engine...</div>;
  }

  const kpis = data?.kpis || {};

  return (
    <div className="flex flex-col gap-2">
      <KPICard
        title="Live Traffic"
        value={kpis.vehicles_detected || '--'}
        unit=" veh"
        trend={2.4}
        trendLabel="vs avg"
        icon={Car}
        color="cyan"
      />
      <KPICard
        title="System Delay"
        value={kpis.system_delay?.toFixed(1) || '--'}
        unit=" min"
        trend={-kpis.delay_reduction?.toFixed(1) || 0}
        trendLabel="improved"
        icon={Clock}
        color="purple"
      />
      <KPICard
        title="Emissions"
        value={kpis.co2_emissions?.toFixed(1) || '--'}
        unit=" kg"
        trend={-4.2}
        trendLabel="reduced"
        icon={Leaf}
        color="emerald"
      />
    </div>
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
          <OperationalPanel 
            title="PRIORITY ACTION"
            actionName="Increase North Green Phase"
            actionValue="+18 sec"
            impacts={[
              { label: "Wait Time", value: -22, unit: "%" },
              { label: "CO₂", value: -14, unit: "%" },
              { label: "Queue", value: -31, unit: "%" }
            ]}
          />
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
