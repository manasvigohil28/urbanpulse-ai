import { useState, useEffect } from 'react'
import { MapContainer, TileLayer, CircleMarker, Tooltip, Popup, ZoomControl, Polyline } from 'react-leaflet'
import { MAP_CONFIG, MAP_LAYERS, getDensityColor } from '@config/map'
import { cityService } from '@services/city'
import { cameraService } from '@services/camera'
import { Activity, AlertTriangle, Camera, Signal, Navigation } from 'lucide-react'
import { cn } from '@utils'

// =============================================
// COMPONENT: maps/CityMap — The Heart of Mission Control
// =============================================

function LayerToggle({ layer, active, icon: Icon, label, onToggle }) {
  return (
    <button
      onClick={() => onToggle(layer)}
      className={cn(
        'flex items-center gap-1.5 px-2 py-1 rounded-[3px] text-[9px] font-mono uppercase tracking-widest transition-all duration-200',
        active
          ? 'bg-cyan-500/20 text-cyan-400 border border-cyan-500/30 shadow-glow-cyan'
          : 'bg-white/[0.02] text-text-tertiary border border-white/[0.05] hover:bg-white/[0.05] hover:text-text-secondary'
      )}
    >
      <Icon size={10} />
      {label}
    </button>
  )
}

// Synthetic active paths to make the map feel alive
const ACTIVE_PATHS = [
  { id: 'p1', positions: [[19.0760, 72.8777], [19.0800, 72.8800], [19.0850, 72.8850]], color: '#00E5FF' }, // cyan
  { id: 'p2', positions: [[19.0600, 72.8600], [19.0650, 72.8700], [19.0700, 72.8750]], color: '#8B5CF6' }, // purple
  { id: 'p3', positions: [[19.0850, 72.8650], [19.0900, 72.8700], [19.0950, 72.8750]], color: '#10B981' }, // green
]

export default function CityMap({ className, initialLayers, showLayerToggles = true }) {
  const defaults = MAP_LAYERS.filter(l => l.defaultActive).map(l => l.id)
  const [activeLayers, setActiveLayers] = useState([...(initialLayers || defaults), 'paths'])

  const [trafficZones, setTrafficZones] = useState([])
  const [mapIncidents, setMapIncidents] = useState([])
  const [cameras, setCameras] = useState([])

  useEffect(() => {
    let active = true
    async function load() {
      try {
        const [zones, incidents, cams] = await Promise.all([
          cityService.getTrafficZones(),
          cityService.getMapIncidents(),
          cameraService.getFeeds()
        ])
        if (active) {
          setTrafficZones(zones)
          setMapIncidents(incidents)
          setCameras(cams)
        }
      } catch (err) {
        console.error('Failed to load map layers:', err)
      }
    }
    load()
    return () => { active = false }
  }, [])

  const toggle = (layer) => setActiveLayers(prev =>
    prev.includes(layer) ? prev.filter(l => l !== layer) : [...prev, layer]
  )

  const has = (layer) => activeLayers.includes(layer)

  return (
    <div className={cn('relative flex flex-col bg-bg-base border border-border-default/50 rounded overflow-hidden shadow-el-1', className)}>
      {/* Overlays */}
      <div className="absolute top-0 left-0 right-0 z-[400] px-4 pt-4 flex items-start justify-between pointer-events-none">
        
        {/* Mission Control Live Badge */}
        <div className="bg-bg-elevated/80 backdrop-blur-md px-3 py-2 rounded-[3px] border border-cyan-500/30 shadow-glow-cyan pointer-events-auto">
          <div className="flex items-center gap-2">
            <div className="w-1.5 h-1.5 rounded-full bg-cyan-400 animate-pulse-fast shadow-glow-cyan" />
            <span className="text-[10px] font-mono text-cyan-400 uppercase tracking-widest">Live Mission Map</span>
          </div>
          <div className="text-[9px] text-text-tertiary font-mono mt-1 uppercase tracking-wider">
            Tracking 847 nodes · AI Active
          </div>
        </div>

        {/* Layer toggles */}
        {showLayerToggles && (
          <div className="flex flex-col gap-1.5 items-end pointer-events-auto bg-bg-elevated/50 backdrop-blur-md p-2 rounded-[3px] border border-border-default/30">
            <div className="flex flex-col gap-1.5">
              <LayerToggle layer="traffic"   active={has('traffic')}   icon={Activity}     label="Junctions" onToggle={toggle} />
              <LayerToggle layer="paths"     active={has('paths')}     icon={Navigation}   label="Routes"    onToggle={toggle} />
              <LayerToggle layer="incidents" active={has('incidents')} icon={AlertTriangle} label="Incidents" onToggle={toggle} />
              <LayerToggle layer="cameras"   active={has('cameras')}   icon={Camera}       label="Cameras"   onToggle={toggle} />
            </div>
          </div>
        )}
      </div>

      {/* Leaflet map */}
      <MapContainer
        center={MAP_CONFIG.center}
        zoom={MAP_CONFIG.zoom}
        minZoom={MAP_CONFIG.minZoom}
        maxZoom={MAP_CONFIG.maxZoom}
        zoomControl={false}
        style={{ height: '100%', width: '100%', minHeight: '400px', backgroundColor: '#050816' }}
      >
        <TileLayer 
          url={MAP_CONFIG.tileUrl} 
          attribution={MAP_CONFIG.attribution} 
          className="map-tiles-dark"
        />
        <ZoomControl position="bottomright" />

        {/* Synthetic AI Prediction Routes */}
        {has('paths') && ACTIVE_PATHS.map(path => (
          <Polyline 
            key={path.id}
            positions={path.positions}
            pathOptions={{
              color: path.color,
              weight: 3,
              opacity: 0.8,
              dashArray: '4 8',
              lineCap: 'round',
            }}
            className="animate-data-stream"
          />
        ))}

        {/* Traffic density circles (Pulsing Junctions) */}
        {has('traffic') && trafficZones.map(zone => {
          const color = getDensityColor(zone.density)
          return (
            <CircleMarker
              key={zone.id}
              center={[zone.lat, zone.lng]}
              radius={Math.round(zone.density * 25) + 10}
              pathOptions={{
                color:       color,
                fillColor:   color,
                fillOpacity: 0.15,
                weight:      1.5,
                opacity:     0.8,
                className:   'animate-pulse-slow'
              }}
            >
              <Tooltip>
                <span className="text-xs font-mono">{zone.name}</span><br />
                <span className="text-xs font-mono text-cyan-400">Load: {Math.round(zone.density * 100)}%</span>
              </Tooltip>
            </CircleMarker>
          )
        })}

        {/* Incidents */}
        {has('incidents') && mapIncidents.map(inc => (
          <CircleMarker
            key={inc.id}
            center={[inc.lat, inc.lng]}
            radius={6}
            pathOptions={{
              color:       inc.severity === 'critical' ? '#EF4444' : inc.severity === 'high' ? '#F97316' : '#F59E0B',
              fillColor:   inc.severity === 'critical' ? '#EF4444' : inc.severity === 'high' ? '#F97316' : '#F59E0B',
              fillOpacity: 0.9,
              weight:      1,
              className:   'animate-pulse-fast'
            }}
          >
            <Popup>
              <div className="text-[10px] font-mono p-1 bg-bg-elevated text-text-primary border border-border-emphasis">
                <div className="font-bold uppercase tracking-wider text-red-400 mb-1">{inc.type}</div>
                <div className="text-text-secondary">{inc.label}</div>
              </div>
            </Popup>
          </CircleMarker>
        ))}

        {/* Cameras */}
        {has('cameras') && cameras.map(cam => (
          <CircleMarker
            key={cam.id}
            center={[cam.lat, cam.lng]}
            radius={4}
            pathOptions={{
              color:       cam.status === 'offline' ? '#64748B' : cam.anomaly ? '#F59E0B' : '#00E5FF',
              fillColor:   cam.status === 'offline' ? '#1C273C' : cam.anomaly ? '#F59E0B' : '#00E5FF',
              fillOpacity: 1,
              weight:      1,
            }}
          >
            <Tooltip>
              <span className="text-[10px] font-mono uppercase">{cam.name}</span>
            </Tooltip>
          </CircleMarker>
        ))}
      </MapContainer>

      {/* Legend */}
      <div className="absolute bottom-4 left-4 z-[400] bg-bg-elevated/80 backdrop-blur-md px-3 py-2 rounded-[3px] border border-border-default/50">
        <div className="text-[9px] font-mono text-text-tertiary uppercase tracking-widest mb-1.5">Node Density</div>
        <div className="flex gap-3">
          {[{ c: '#10B981', l: 'Stable' }, { c: '#F59E0B', l: 'Heavy' }, { c: '#EF4444', l: 'Critical' }].map(({ c, l }) => (
            <div key={l} className="flex items-center gap-1.5">
              <div className="w-1.5 h-1.5 rounded-full shadow-[0_0_5px_currentColor]" style={{ backgroundColor: c, color: c }} />
              <span className="text-[9px] font-mono uppercase tracking-wider text-text-secondary">{l}</span>
            </div>
          ))}
        </div>
      </div>
    </div>
  )
}
