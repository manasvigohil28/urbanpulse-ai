# UrbanPulse AI — API Reference

## Base URL
http://localhost:8000/api/v1

## Endpoints

### Dashboard
- GET /dashboard/summary — City health + system status
- GET /dashboard/kpis — KPI metric cards
- GET /dashboard/alerts — Active alerts
- GET /dashboard/events — Event timeline

### Traffic
- GET /traffic/volume — Hourly volume vs baseline
- GET /traffic/intersections — Top congested intersections
- GET /traffic/los — Network LOS distribution

### Cameras
- GET /cameras — All camera feeds
- GET /cameras/:id — Single camera
- GET /cameras/anomalies — Active anomaly cameras

### Predictions
- GET /predictions/congestion — 15/30/60 min forecasts
- POST /predictions/events — Event impact prediction

### Simulation
- GET /simulation/scenarios — Saved scenarios
- POST /simulation/run — Execute Monte Carlo simulation
- GET /simulation/results/:id — Simulation results

### AI Copilot
- POST /copilot/chat — Send message to AI
- GET /copilot/history — Conversation history
