# UrbanPulse AI

> Predictive traffic intelligence for city control rooms — computer vision to
> signal recommendation, with the reasoning attached.

![Live detection and tracking](docs/media/urbanpulse-demo.gif)

*YOLO11n + ByteTrack on 1080p road footage. Boxes are detections, `#n` are
persistent track IDs, arrows are estimated motion. The panel is live output from
the Understanding Engine — vehicle mix, speed, queue, density, Level of Service
and incident flags, recomputed every frame.*

---

## Objective

**Move traffic control from reactive to predictive.**

City signals mostly run fixed-time plans that ignore what is actually on the
road. Operators learn about congestion once it has already formed, and by then
the only available response is to manage the queue rather than prevent it.

UrbanPulse AI closes that gap. It watches every junction through CCTV, converts
raw video into traffic state, forecasts congestion 5–15 minutes ahead, and
proposes coordinated signal timings before the jam exists.

Critically, it does not ask the operator to trust a black box. Every
recommendation arrives with the reasoning that produced it, the expected
impact, a fallback plan and a rollback condition — so a human can accept or
reject it on the evidence, and undo it if the city behaves unexpectedly.

The goal is a decision-support system a control room would actually use, not an
autonomous one it would have to obey.

---

## What it does

```
 CCTV ─▶ Vision ─▶ Understanding ─▶ CityState ─▶ Prediction ─▶ Optimization ─▶ Decision
         YOLO11n    7 modules        aggregate    5/10/15 min   green-time      City Mission
         ByteTrack                                forecast      reallocation    + reasoning
```

| Stage | Responsibility | Output |
|---|---|---|
| **Vision** | Detect and track vehicles across frames | `DetectionResult` |
| **Understanding** | Count, lane use, speed, queue, density, LOS, incidents | `ObservationResult` |
| **Aggregation** | Fuse all cameras into one city picture | `CityState` |
| **Prediction** | Forecast speed, queue, density, congestion risk + why | `PredictedCityState` |
| **Optimization** | Reallocate green time, coordinate green waves | `OptimizedCitySignals` |
| **Decision** | Priority, approval, execution plan, risks, rollback | `CityMission` |

The five stages run on a background scheduler, not inside the request path.
FastAPI endpoints only read the latest cached state, so no HTTP request ever
waits on inference — the dashboard stays responsive regardless of model load.

---

## Measured performance

Measured on commodity CPU hardware. Nothing here is projected or estimated.

| Measurement | Value |
|---|---|
| Vision inference | **107 ms/frame** @ 640px · **731 ms/frame** @ 1280px |
| Full city cycle, 4 cameras | **~400–470 ms** end-to-end across all five stages |
| 500-frame tracking run | **702 unique track IDs**, peak **38** concurrent vehicles |
| LOS classification spread | C: 82 · D: 269 · E: 142 frames |
| API surface | **10/10 endpoints** serving live engine output |

Reproduce the vision figures:

```bash
cd ai-engine
python tools/annotate_video.py --source datasets/videos/vehicles-2.mp4 --imgsz 1280
```

---

## Stack

**AI Engine** — Python · Ultralytics YOLO11n · ByteTrack (supervision) · OpenCV
**Backend** — FastAPI · Uvicorn · Pydantic · threaded background runtime
**Frontend** — React 18 · Vite · Tailwind · TanStack Query · React Leaflet · Recharts

---

## Running it

```bash
# Backend + AI runtime
cd backend
pip install -r requirements.txt
uvicorn app.main:app --reload          # http://localhost:8000/docs

# Frontend
cd frontend
npm install
npm run dev                            # http://localhost:5173
```

The AI runtime starts with the backend. Give it ~10 seconds to fill the
observation window before the dashboard shows data.

Traffic videos are not committed (size). Fetch the samples the config expects:

```python
from supervision.assets import download_assets, VideoAssets
download_assets(VideoAssets.VEHICLES)     # into ai-engine/datasets/videos/
download_assets(VideoAssets.VEHICLES_2)
```

Any camera whose source file is missing falls back to a synthetic detector so
the pipeline still runs end to end.

---

## Layout

```
ai-engine/      Vision, Understanding, Prediction, Optimization, Decision
  vision/         YOLO11n + ByteTrack + video source abstraction
  understanding/  7 traffic-metric modules
  prediction/     forecasting + explainability
  optimization/   signal timing, green waves, impact estimates
  decision/       missions, risk, rollback, digital twin
  tools/          annotate_video.py — renders the demo above
  training/       dataset prep, fine-tuning, baseline-vs-tuned eval
backend/        FastAPI; app/ai/ hosts the background runtime
frontend/       React + Vite mission-control dashboard (12 pages)
```

---

## Training a custom detector

The running system uses pretrained COCO weights. `ai-engine/training/` is the
path from that to a model fine-tuned on this project's own footage.

```bash
cd ai-engine
python -I training/prepare_dataset.py --every 20 --limit 150   # sample + pre-label
# correct the boxes in CVAT / Roboflow / labelImg,
# then delete datasets/traffic/LABELS_UNREVIEWED
python -I training/train.py --epochs 50 --freeze 10            # fine-tune
python -I training/evaluate.py --finetuned runs/detect/traffic_finetune/weights/best.pt
```

Step 1 is **model-assisted annotation** — the pretrained model drafts the boxes
so the human corrects rather than draws from scratch.

`evaluate.py` scores both models on the same images under the same metric. The
baseline predicts 80 COCO classes and the fine-tuned model predicts 4, so it
builds a COCO-indexed copy of the validation labels and restricts scoring to
car/motorcycle/bus/truck — comparing across mismatched label spaces would
produce a confident, meaningless number. It also refuses to report results
while the labels are still uncorrected drafts, since the baseline would be
graded against its own predictions.

---

## Scope

Working end to end: detection, tracking, all seven understanding modules, city
aggregation, forecasting, signal optimization with green-wave coordination, and
mission generation with reasoning trees — all reaching the API and rendering
live in the dashboard.

Deliberately out of scope for this build:

- **Recommends, does not control.** No physical signal-controller integration.
- **Detection accuracy is not yet quantified.** The model is pretrained, not
  fine-tuned; `training/` produces an mAP figure once a labelled set exists.
- **Fuel and CO₂ are model estimates** from the optimizer's percentage
  improvements using standard idling assumptions, not measured savings.
- **The Copilot is a rule-based lookup over live state, not an LLM** — and the
  page says so rather than implying otherwise.

## Roadmap

1. Annotate the dataset and run the training pipeline for a measured mAP
2. Graph-based dynamic rerouting (Dijkstra / A* / Yen's K-shortest paths)
3. Operator approve/reject wired through to mission state
4. RTSP ingest against live camera streams
