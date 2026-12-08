import React from 'react';
import { useSystemHealth } from '../../hooks/useSystemHealth';
import { ArrowRight, Eye, Brain, LineChart, Cpu, Zap, Activity } from 'lucide-react';
import { Skeleton } from '../../components/common/Skeleton';

const PipelineNode = ({ icon, name, latency, isActive }) => (
  <div className={`relative flex flex-col items-center justify-center p-6 rounded-2xl border ${isActive ? 'bg-emerald-500/10 border-emerald-500/50 shadow-[0_0_30px_rgba(52,211,153,0.2)]' : 'bg-slate-900 border-slate-700'}`}>
    <div className={`mb-3 ${isActive ? 'text-emerald-400' : 'text-slate-400'}`}>
      {icon}
    </div>
    <div className={`text-sm font-semibold mb-1 ${isActive ? 'text-emerald-300' : 'text-slate-300'}`}>{name}</div>
    <div className="font-mono text-xs text-slate-500">{latency} ms</div>
  </div>
);

const PipelineEdge = ({ isActive }) => (
  <div className="flex-1 flex items-center justify-center px-4">
    <div className={`h-0.5 w-full relative ${isActive ? 'bg-emerald-500/30' : 'bg-slate-800'}`}>
      {isActive && (
        <div className="absolute top-1/2 left-0 w-full h-full -translate-y-1/2 overflow-hidden">
           <div className="w-1/2 h-full bg-emerald-400 animate-[translate-x-full_1s_linear_infinite]" style={{ boxShadow: '0 0 10px 2px rgba(52,211,153,0.5)' }}></div>
        </div>
      )}
      <ArrowRight size={16} className={`absolute top-1/2 right-0 -translate-y-1/2 translate-x-1/2 ${isActive ? 'text-emerald-400' : 'text-slate-700'}`} />
    </div>
  </div>
);

export default function AIRuntimeMonitor() {
  const { data, isLoading } = useSystemHealth();

  if (isLoading) {
    return (
      <div className="p-8 space-y-6">
        <Skeleton className="h-10 w-1/3" />
        <Skeleton className="h-64 w-full" />
      </div>
    );
  }

  const isRunning = data?.backend === 'running';

  return (
    <div className="p-8 max-w-7xl mx-auto h-[80vh] flex flex-col justify-center">
      <div className="mb-12 text-center">
        <h1 className="text-4xl font-light text-slate-100 mb-4 flex items-center justify-center gap-3">
          <Activity className="text-emerald-400" size={32}/> AI Runtime Pipeline
        </h1>
        <p className="text-slate-400 text-lg">Live inference execution graph across all subsystems.</p>
        <div className="mt-6 inline-flex items-center gap-4 bg-slate-900 border border-slate-700 rounded-full px-6 py-2 shadow-lg">
           <div className="text-slate-300">Total Latency:</div>
           <div className="text-2xl font-mono text-emerald-400 font-light">{data?.average_latency?.toFixed(1) || '--'} ms</div>
        </div>
      </div>

      <div className="flex items-center justify-between w-full max-w-5xl mx-auto">
        <PipelineNode icon={<Eye size={24}/>} name="Vision Engine" latency={18} isActive={isRunning} />
        <PipelineEdge isActive={isRunning} />
        <PipelineNode icon={<Brain size={24}/>} name="Understanding" latency={2} isActive={isRunning} />
        <PipelineEdge isActive={isRunning} />
        <PipelineNode icon={<LineChart size={24}/>} name="Prediction" latency={1.5} isActive={isRunning} />
        <PipelineEdge isActive={isRunning} />
        <PipelineNode icon={<Cpu size={24}/>} name="Optimization" latency={1} isActive={isRunning} />
        <PipelineEdge isActive={isRunning} />
        <PipelineNode icon={<Zap size={24}/>} name="Decision" latency={2} isActive={isRunning} />
      </div>
      
      <div className="mt-16 text-center text-slate-500 text-sm font-mono">
        Polling Rate: 1000ms | Transport: REST (WebSocket Ready)
      </div>
    </div>
  );
}
