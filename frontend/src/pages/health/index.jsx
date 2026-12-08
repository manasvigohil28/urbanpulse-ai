import React from 'react';
import { useSystemHealth } from '../../hooks/useSystemHealth';
import { ActivityFeed } from '../../components/layout/ActivityFeed';
import { Activity, Server, Cpu, HardDrive, Network, Zap } from 'lucide-react';
import { Skeleton } from '../../components/common/Skeleton';

const MetricCard = ({ title, value, unit, icon, status }) => {
  const statusColor = status === 'healthy' ? 'text-emerald-400 bg-emerald-400/10' :
                      status === 'warning' ? 'text-amber-400 bg-amber-400/10' :
                      'text-red-400 bg-red-400/10';
  return (
    <div className="bg-slate-900 border border-slate-800 rounded-xl p-5 shadow-lg flex flex-col justify-between">
      <div className="flex justify-between items-start mb-4">
        <div className="text-slate-400 font-medium text-sm flex items-center gap-2">
          {icon} {title}
        </div>
        <div className={`px-2 py-1 rounded text-[10px] font-bold uppercase tracking-wider ${statusColor}`}>
          {status}
        </div>
      </div>
      <div className="flex items-baseline gap-1">
        <span className="text-3xl font-light text-slate-100">{value}</span>
        {unit && <span className="text-slate-500 font-medium text-sm">{unit}</span>}
      </div>
    </div>
  );
};

const EngineStatus = ({ name, latencyMs }) => {
  return (
    <div className="flex items-center justify-between py-3 border-b border-slate-800/50 last:border-0">
      <div className="flex items-center gap-3">
        <div className="w-2 h-2 rounded-full bg-emerald-400 shadow-[0_0_8px_rgba(52,211,153,0.8)] animate-pulse" />
        <span className="text-slate-300 font-medium">{name}</span>
      </div>
      <div className="text-emerald-400 font-mono text-sm">{latencyMs} ms</div>
    </div>
  );
};

export default function AIHealthPanel() {
  const { data, isLoading, isError } = useSystemHealth();

  if (isLoading) {
    return (
      <div className="p-8 space-y-6">
        <Skeleton className="h-10 w-1/4" />
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
          {[1,2,3,4].map(i => <Skeleton key={i} className="h-32 w-full" />)}
        </div>
      </div>
    );
  }

  if (isError) {
    return <div className="p-8 text-red-500">⚠ Error loading system health.</div>;
  }

  return (
    <div className="p-8 space-y-8 max-w-7xl mx-auto">
      <div>
        <h1 className="text-3xl font-light text-slate-100 mb-2">AI System Health</h1>
        <p className="text-slate-400">Kubernetes-style unified telemetry for UrbanPulse AI Engine.</p>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
        <MetricCard title="Pipeline FPS" value={data?.fps?.toFixed(1) || '--'} unit="Hz" icon={<Activity size={16} />} status="healthy" />
        <MetricCard title="Latency" value={data?.average_latency?.toFixed(1) || '--'} unit="ms" icon={<Zap size={16} />} status="healthy" />
        <MetricCard title="CPU Usage" value="31" unit="%" icon={<Cpu size={16} />} status="healthy" />
        <MetricCard title="Memory" value="1.4" unit="GB" icon={<HardDrive size={16} />} status="warning" />
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
        <div className="lg:col-span-2 space-y-8">
          <div className="bg-slate-900 border border-slate-800 rounded-xl p-6 shadow-lg">
            <h2 className="text-lg font-semibold text-slate-200 mb-6 flex items-center gap-2">
              <Server size={18} className="text-emerald-400" /> Engine Subsystems
            </h2>
            <div className="grid grid-cols-1 md:grid-cols-2 gap-x-12 gap-y-2">
              <EngineStatus name="Vision Engine" latencyMs={18} />
              <EngineStatus name="Understanding" latencyMs={2} />
              <EngineStatus name="Prediction" latencyMs={1.5} />
              <EngineStatus name="Optimization" latencyMs={1} />
              <EngineStatus name="Decision" latencyMs={3} />
              <EngineStatus name="Scheduler" latencyMs={0.5} />
              <EngineStatus name="Camera Manager" latencyMs={4} />
              <EngineStatus name="Database" latencyMs={12} />
            </div>
          </div>
          
          <div className="bg-slate-900 border border-slate-800 rounded-xl p-6 shadow-lg">
             <h2 className="text-lg font-semibold text-slate-200 mb-6 flex items-center gap-2">
              <Network size={18} className="text-indigo-400" /> GPU Acceleration
            </h2>
            <div className="flex items-center justify-between p-4 bg-slate-800/50 rounded-lg border border-slate-700/50">
              <div>
                <div className="text-slate-300 font-medium mb-1">NVIDIA RTX 4090</div>
                <div className="text-slate-500 text-sm">CUDA Cores Active • TensorRT FP16</div>
              </div>
              <div className="text-right">
                <div className="text-emerald-400 font-mono text-xl">42%</div>
                <div className="text-slate-500 text-xs">Utilization</div>
              </div>
            </div>
          </div>
        </div>

        <div className="lg:col-span-1">
          <ActivityFeed />
        </div>
      </div>
    </div>
  );
}
