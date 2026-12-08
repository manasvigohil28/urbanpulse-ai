# UrbanPulse AI — Frozen Architecture Rules

## Mandatory Folder Structure

All code for this project MUST follow this exact monorepo layout:

```
urbanpulse-ai/
├── frontend/        ← React app — ALL frontend work goes here
├── backend/         ← FastAPI — all Python backend
├── ai-engine/       ← ML modules
├── docs/            ← Documentation only
├── assets/          ← Branding, presentations
├── demo/            ← Demo videos/screenshots
└── .github/
```

### Frontend Internal Structure (FROZEN)
```
frontend/src/
├── components/      ← Pure UI components only (no data fetching)
│   ├── common/      ← Button, Card, Badge, Modal, Loader, EmptyState, ErrorState, Toast
│   ├── layout/      ← Sidebar, TopBar, AppLayout, CommandPalette
│   ├── dashboard/   ← KPIGrid, KPICard, HealthScore, AlertsPanel, QuickActions, RecentEvents, RecommendationPanel, OverviewHeader
│   ├── camera/      ← CameraFeed, CameraGrid, DetectionOverlay, CameraControls
│   ├── maps/        ← CityMap, JunctionMarker, HeatmapLayer, TrafficFlow, RouteOverlay
│   ├── charts/      ← TrafficChart, PredictionChart, EmissionChart, TrendChart
│   ├── simulation/  ← ScenarioCard, SimulationTimeline, ComparisonPanel, RecommendationCard
│   └── copilot/     ← ChatPanel, MessageBubble, PromptSuggestions, AIThinking
├── pages/           ← One folder per route, each has index.jsx
│   ├── overview/    ← Route: /
│   ├── observe/     ← Route: /observe
│   ├── predict/     ← Route: /predict
│   ├── optimize/    ← Route: /optimize
│   ├── simulate/    ← Route: /simulate
│   ├── measure/     ← Route: /measure
│   ├── reports/     ← Route: /reports
│   ├── copilot/     ← Route: /copilot (not /ai-copilot or /chat)
│   ├── settings/    ← Route: /settings
│   └── not-found/   ← Route: *
├── features/        ← Custom hooks that orchestrate page data
│   ├── overview/    ← useOverviewData()
│   ├── observe/     ← useObserveData()
│   ├── predict/     ← usePredictData()
│   ├── optimize/    ← placeholder
│   ├── simulate/    ← useSimulation()
│   ├── measure/     ← placeholder
│   └── copilot/     ← useCopilot()
├── services/        ← Data access layer (mock now, FastAPI later)
│   ├── api/         ← Base HTTP client
│   ├── camera/      ← cameraService
│   ├── dashboard/   ← dashboardService
│   ├── prediction/  ← predictionService
│   ├── simulation/  ← simulationService
│   └── copilot/     ← copilotService
├── data/            ← Mock data SPLIT BY DOMAIN (no single mockData.js)
│   ├── dashboard.js
│   ├── camera.js
│   ├── city.js
│   ├── simulation.js
│   └── reports.js
├── config/          ← App-wide configuration
│   ├── api.js       ← BASE_URL, endpoints
│   ├── map.js       ← Leaflet config, city zones
│   ├── routes.js    ← Route paths + navigation metadata
│   └── theme.js     ← Design tokens as JS constants
├── types/           ← JSDoc type documentation
│   ├── trafficModel.js
│   ├── cameraModel.js
│   ├── signalModel.js
│   └── reportModel.js
├── styles/
│   ├── globals.css  ← Base reset + Leaflet/Recharts overrides
│   ├── theme.css    ← CSS custom properties
│   └── animations.css ← All keyframes
├── context/         ← AppContext.jsx only
├── hooks/           ← Generic reusable hooks (not feature-specific)
├── utils/           ← Pure utility functions (cn, formatters)
└── layouts/         ← Layout variants (empty, used by AppLayout)
```

## Architectural Data Flow (MANDATORY)

```
Page (index.jsx)
    ↓ imports
Feature (features/domain/index.js) — useXxxData() hooks
    ↓ uses
Components (components/category/ComponentName/index.jsx)
    ↓ uses
Services (services/domain/index.js) — returns mock or real data
    ↓ will call
FastAPI Backend (/api/v1/...)
```

**Never** put data fetching directly in a component.
**Never** import from `@data/*` directly in a component — always go through a service.
**Never** create a `mockData.js` monolith — always split by domain in `@data/`.

## Path Aliases (vite.config.js)
- `@` → `./src`
- `@components` → `./src/components`
- `@pages` → `./src/pages`
- `@features` → `./src/features`
- `@services` → `./src/services`
- `@hooks` → `./src/hooks`
- `@context` → `./src/context`
- `@config` → `./src/config`
- `@data` → `./src/data`
- `@styles` → `./src/styles`
- `@utils` → `./src/utils`
- `@types` → `./src/types`
- `@assets` → `./src/assets`

## Dev Server
Run from `frontend/` directory: `npm run dev`
NOT from the root `urbanpulse-ai/` directory.

## Prohibited
- NO Docker, Kubernetes, Redis, Nginx, Grafana — unless explicitly requested
- NO additional top-level folders
- NO renaming of existing directories
- NO single-file mockData.js — must stay split by domain
