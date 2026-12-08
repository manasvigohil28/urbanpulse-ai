import React, { useState, useEffect } from 'react';
import { Search, Command, Activity, Zap, FileText, AlertTriangle } from 'lucide-react';
import { useNavigate } from 'react-router-dom';

export const CommandPalette = () => {
  const [isOpen, setIsOpen] = useState(false);
  const [query, setQuery] = useState('');
  const navigate = useNavigate();

  useEffect(() => {
    const down = (e) => {
      if (e.key === 'k' && (e.metaKey || e.ctrlKey)) {
        e.preventDefault();
        setIsOpen((open) => !open);
      }
    };
    document.addEventListener('keydown', down);
    return () => document.removeEventListener('keydown', down);
  }, []);

  if (!isOpen) return null;

  const commands = [
    { id: 'dashboard', name: 'Open Dashboard', icon: <Command size={14}/>, action: () => navigate('/') },
    { id: 'decision', name: 'Open Decision Center', icon: <Zap size={14}/>, action: () => navigate('/decision') },
    { id: 'health', name: 'Go to Health Panel', icon: <Activity size={14}/>, action: () => navigate('/health') },
    { id: 'predict', name: 'Go to Prediction', icon: <Command size={14}/>, action: () => navigate('/predict') },
    { id: 'report', name: 'Generate Report', icon: <FileText size={14}/>, action: () => navigate('/reports') },
    { id: 'emergency', name: 'Emergency Override', icon: <AlertTriangle size={14} className="text-red-500"/>, action: () => console.log('Override triggered') },
  ];

  const filteredCommands = query 
    ? commands.filter(c => c.name.toLowerCase().includes(query.toLowerCase()))
    : commands;

  return (
    <div className="fixed inset-0 z-[100] bg-black/60 backdrop-blur-sm flex items-start justify-center pt-[15vh]">
      <div className="bg-slate-900 border border-slate-700 w-full max-w-lg rounded-xl shadow-2xl overflow-hidden animate-in fade-in zoom-in-95 duration-200">
        <div className="flex items-center border-b border-slate-800 px-4 py-3">
          <Search size={18} className="text-slate-400 mr-3" />
          <input 
            autoFocus
            type="text" 
            className="w-full bg-transparent border-none outline-none text-slate-200 placeholder:text-slate-500 text-lg font-light"
            placeholder="Search commands, cameras, missions..." 
            value={query}
            onChange={(e) => setQuery(e.target.value)}
            onKeyDown={(e) => {
              if (e.key === 'Escape') setIsOpen(false);
              if (e.key === 'Enter' && filteredCommands.length > 0) {
                filteredCommands[0].action();
                setIsOpen(false);
              }
            }}
          />
          <div className="text-xs bg-slate-800 text-slate-400 px-2 py-1 rounded font-mono">ESC</div>
        </div>
        
        <div className="max-h-[60vh] overflow-y-auto p-2">
          {filteredCommands.length === 0 ? (
            <div className="text-center py-6 text-slate-500">No results found.</div>
          ) : (
            filteredCommands.map((cmd) => (
              <button 
                key={cmd.id}
                className="w-full flex items-center px-4 py-3 rounded-lg hover:bg-emerald-500/10 hover:text-emerald-400 text-slate-300 transition-colors group"
                onClick={() => {
                  cmd.action();
                  setIsOpen(false);
                }}
              >
                <span className="mr-3 text-slate-500 group-hover:text-emerald-400">{cmd.icon}</span>
                {cmd.name}
              </button>
            ))
          )}
        </div>
      </div>
    </div>
  );
};
