# UrbanPulse AI

> Predictive traffic intelligence for city control rooms — computer vision to
> signal recommendation, with the reasoning attached.

Traffic signals mostly run fixed-time plans that ignore what is actually on the
road, and operators see congestion only once it has formed. UrbanPulse AI
watches each junction through CCTV, derives traffic state, forecasts congestion
5–15 minutes ahead, and proposes coordinated signal timings — every
recommendation carrying the reasoning, the expected impact, a fallback plan and
a rollback condition, so an operator can accept or reject it on the evidence.

![Live detection and tracking](docs/media/urbanpulse-demo.gif)

*YOLO11n + ByteTrack on 1080p road footage. Boxes are detections, `#n` are
persistent track IDs, arrows are estimated motion. The panel is live output from
the Understanding Engine — vehicle mix, speed, queue, density, Level of Service
and incident flags, recomputed every frame.*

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
waits on inference.

---

## Measured performance

Everything below was measured on this machine (CPU only — no CUDA GPU
available). Nothing here is projected.

| Measurement | Value |
|---|---|
| Vision inference | **107 ms/frame** @ 640px · **731 ms/frame** @ 1280px |
| Full city cycle, 4 cameras | **~470 ms** end-to-end across all five stages |
| 500-frame tracking run | **702 unique track IDs**, peak **38** concurrent vehicles |
| LOS classification spread | C: 82 · D: 269 · E: 142 frames |
| API surface | **10/10 endpoints** serving live engine output |

Reproduce the vision figures:

```bash
cd ai-engine
python tools/annotate_video.py --source datasets/videos/vehicles-2.mp4 --imgsz 1280
```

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

No traffic videos ship with the repo. Fetch the samples the config expects:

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
frontend/       React + Vite mission-control dashboard
```

---

## Training a custom detector

The running system uses pretrained COCO weights. `ai-engine/training/` is the
path from that to a model fine-tuned on this project's own footage.

```bash
cd ai-engine

# 1. Sample frames and pre-label them with the pretrained model
python -I training/prepare_dataset.py --every 20 --limit 150

# 2. Correct the boxes in an annotation tool (CVAT, Roboflow, labelImg),
#    then delete datasets/traffic/LABELS_UNREVIEWED

# 3. Fine-tune
python -I training/train.py --epochs 50 --freeze 10

# 4. Measure what it bought you
python -I training/evaluate.py --finetuned runs/detect/traffic_finetune/weights/best.pt
```

Step 1 is **model-assisted annotation**: the pretrained model drafts the boxes
so the human corrects rather than draws. The drafts are not ground truth, and
step 2 is not optional.

`evaluate.py` scores both models on the same images under the same metric. The
baseline predicts 80 COCO classes and the fine-tuned model predicts 4, so it
builds a COCO-indexed copy of the validation labels and restricts scoring to
car/motorcycle/bus/truck — otherwise the two would be compared across different
label spaces and the result would be meaningless.

While `LABELS_UNREVIEWED` exists, `evaluate.py` prints the table but refuses to
let the numbers stand: with uncorrected drafts the baseline is graded against
its own predictions. On a 24-image smoke run that scored it at 0.826 mAP@50,
which is exactly the kind of number that looks plausible enough to quote.

---

## Honest status

What works end to end: detection, tracking, all seven understanding modules,
city aggregation, forecasting, signal optimization with green-wave
coordination, mission generation with reasoning trees — all reaching the API.

What does not, and is not claimed to:

- **No GPU.** Every figure above is CPU-only; real-time multi-camera needs CUDA.
- **No accuracy number yet.** Detection quality is observed, not measured.
  The training pipeline above produces one, but it needs a human-corrected
  dataset first — so there is still no mAP figure to quote.
- **Fuel and CO₂ are model estimates** derived from the optimizer's percentage
  improvements using standard idling assumptions — not measured savings.
- **No hardware control.** The system recommends; it does not drive physical
  signal controllers.
- **Emergency vehicle priority is unreachable from vision.** The logic exists,
  but COCO has no ambulance class, so nothing can currently trigger it.
- **Track fragmentation.** 702 IDs against a peak of 38 vehicles means
  ByteTrack re-issues IDs through occlusions — a known tuning gap.
- **Simulate and Measure pages serve static data.** Not yet wired to the engine.
- **The Copilot is rule-based, not an LLM.** There is no language model in
  this project. It routes questions by keyword to lookups over live pipeline
  state and refuses anything outside that. The page says so.

## Next

1. Annotate the dataset and run the training pipeline for a real mAP figure
2. GPU inference for real-time throughput
3. Graph-based dynamic rerouting (Dijkstra / A* / Yen's K-shortest paths)
4. Operator approve/reject wired through to mission state
