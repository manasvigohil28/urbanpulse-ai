# UrbanPulse AI — UI Guidelines

## Color Palette
- Primary (Electric Blue): #0072F5
- AI/Intelligence (Cyan): #06B6D4
- Simulation (Violet): #8B5CF6
- Emissions (Tangerine): #F97316
- Background Base: #080A12

## Typography
- Display headings: **Syne** (700/800)
- UI text: **Inter** (400/500/600)
- Data/Numbers: **IBM Plex Mono** (400/500)

## Component Rules
1. All numbers use ont-mono class (tabular numerals)
2. Every AI element uses cyan color scheme
3. Glass effect: ackdrop-filter: blur(16px) minimum
4. Border: always gba(255,255,255,0.08) or higher

## Page Architecture
`
Page → Feature hook → Components → Service → Data/API
`
"@ | Set-Content "docs\ui-guidelines.md" -Encoding UTF8

@"
# UrbanPulse AI — Product Roadmap

## Phase 1 — Hackathon (Current)
- [x] Frontend shell with all 9 pages
- [x] Mock data architecture
- [x] AI Copilot (simulated)
- [x] Simulation wizard
- [x] Emissions dashboard

## Phase 2 — Post-Hackathon
- [ ] FastAPI backend
- [ ] Real CCTV feed integration
- [ ] T-GNN model deployment
- [ ] Signal controller API
- [ ] Real-time WebSocket updates

## Phase 3 — Production
- [ ] Multi-city support
- [ ] Operator authentication
- [ ] Audit logging
- [ ] Mobile app
