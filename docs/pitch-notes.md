# UrbanPulse AI — Pitch Notes

## Problem
Urban traffic control is reactive. Signals run fixed-time plans that ignore
what is actually on the road, and operators only see congestion once it has
already formed.

## Solution
UrbanPulse AI watches every junction through CCTV, derives traffic state,
forecasts congestion 5–15 minutes ahead, and recommends coordinated signal
timings — each with a reasoning chain an operator can read and approve.

## What runs today (measured, not projected)

| Metric | Measured value | How |
|---|---|---|
| Detection + tracking | YOLO11n + ByteTrack | 1080p road footage |
| Vehicles tracked in a 500-frame run | 702 unique track IDs, peak 38 concurrent | `tools/annotate_video.py` |
| Vision inference | ~107 ms/frame @ 640px, ~731 ms/frame @ 1280px | CPU, no GPU available |
| Full city cycle | ~470 ms for 4 cameras end-to-end | Vision → Understanding → Prediction → Optimization → Decision |
| Live API endpoints | 10/10 serving engine output | `pytest`-free smoke run against the ASGI app |

## Honest limitations

- **No GPU.** All figures above are CPU-only. Real-time rates need CUDA.
- **Not validated against ground truth.** No labelled dataset, so there is no
  accuracy or mAP figure — detection quality is observed, not measured.
- **Impact figures are model estimates.** Fuel and CO₂ numbers are derived
  from the optimizer's percentage improvements using standard idling
  assumptions. They are not measured savings and must not be quoted as such.
- **No hardware control.** The system emits recommendations; it does not
  drive physical signal controllers.
- **Track fragmentation.** 702 IDs for a peak of 38 vehicles indicates
  ByteTrack is re-issuing IDs through occlusions — a known tuning gap.

## Differentiation vs traditional systems

| Feature | Traditional ITS | UrbanPulse AI |
|---|---|---|
| Signal control | Fixed-time plans | Pressure-based green-time reallocation each cycle |
| Incident detection | Human monitoring | Rule engine over tracked-object kinematics |
| Planning | Post-hoc analysis | 5/10/15-minute forecast per junction |
| Operator trust | Black box | Reasoning tree, alternative plans, rollback conditions |

## Roadmap
1. Labelled dataset + fine-tuning; report real precision/recall
2. GPU inference for real-time multi-camera throughput
3. Graph-based dynamic rerouting (Dijkstra / A* / Yen's K-shortest)
4. Hardware-in-the-loop signal controller integration
