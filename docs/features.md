# UrbanPulse AI — System Architecture

## Overview
Page → Feature → Components → Services → Backend

## Tech Stack
- **Frontend**: React 18, Vite, Tailwind CSS, Framer Motion, React Leaflet, Recharts
- **Backend**: FastAPI (Python), PostgreSQL, Redis (future)
- **AI Engine**: PyTorch — Temporal Graph Neural Network (T-GNN)
- **CV Module**: YOLOv8 + DeepSORT for vehicle detection and tracking

## Data Flow
`
CCTV Feeds → AI Vision Engine → FastAPI → WebSocket → React Frontend
                    ↓
            Prediction Engine
                    ↓
            Signal Controller (SCATS API)
`
"@ | Set-Content "docs\architecture.md" -Encoding UTF8

@"
# UrbanPulse AI — Feature Specification

## Core Features
1. **Overview Dashboard** — Real-time KPIs, live city map, alert feed
2. **Observe** — CCTV camera grid + City Digital Twin
3. **Predict** — AI congestion forecasting (15/30/60 min horizons)
4. **Optimize** — Dynamic signal timing control *(Phase 2)*
5. **Simulate** — Monte Carlo scenario simulation engine
6. **Measure** — Emissions tracking and attribution
7. **Reports** — AI-generated briefings and compliance reports
8. **AI Copilot** — Natural language traffic intelligence chat
