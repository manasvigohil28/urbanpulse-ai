"""
UrbanPulse AI — Annotated Video Renderer
=========================================
Runs the real Vision + Understanding stack over a traffic video and writes an
annotated MP4: YOLO boxes, persistent ByteTrack IDs, motion vectors, and a live
telemetry panel (count, mix, speed, queue, density, Level of Service, incidents).

This is the visual proof that the pipeline works on real footage — not a
separate demo script. It instantiates the same VisionPipeline and
ObservationEngine the backend runtime uses.

Usage
-----
    python tools/annotate_video.py --source datasets/videos/vehicles-2.mp4

    # Higher recall on distant vehicles (slower on CPU)
    python tools/annotate_video.py --source <file> --imgsz 1280 --conf 0.25

    # Full clip instead of the first 450 frames
    python tools/annotate_video.py --source <file> --max-frames 0
"""

from __future__ import annotations

import argparse
import logging
import sys
import time
from pathlib import Path

import cv2
import numpy as np

# Make the ai-engine package importable when run as a script
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from understanding.observation_engine import ObservationEngine   # noqa: E402
from vision.config import IntersectionConfig, VisionConfig        # noqa: E402
from vision.model_loader import ModelLoader                       # noqa: E402
from vision.pipeline import VisionPipeline                        # noqa: E402

logging.basicConfig(level=logging.WARNING, format="%(levelname)s %(message)s")

# ── Appearance ───────────────────────────────────────────────────────────────

# BGR, one per vehicle class
COLORS = {
    "car":   (120, 255, 120),
    "bike":  (80, 255, 255),
    "bus":   (255, 170, 80),
    "truck": (120, 160, 255),
}
DEFAULT_COLOR = (200, 200, 200)

LOS_COLORS = {
    "A": (120, 255, 120), "B": (150, 255, 180), "C": (120, 240, 255),
    "D": (90, 190, 255),  "E": (90, 130, 255),  "F": (90, 90, 255),
}

FONT = cv2.FONT_HERSHEY_SIMPLEX


def draw_tracks(frame: np.ndarray, tracked) -> None:
    """Draw one bounding box, label and motion vector per tracked vehicle."""
    for obj in tracked:
        x1, y1, x2, y2 = int(obj.x1), int(obj.y1), int(obj.x2), int(obj.y2)
        vtype = obj.vehicle_type.value if hasattr(obj.vehicle_type, "value") else str(obj.vehicle_type)
        color = COLORS.get(vtype, DEFAULT_COLOR)

        cv2.rectangle(frame, (x1, y1), (x2, y2), color, 2)

        label = f"#{obj.track_id} {vtype} {obj.confidence:.2f}"
        (tw, th), _ = cv2.getTextSize(label, FONT, 0.45, 1)
        cv2.rectangle(frame, (x1, y1 - th - 7), (x1 + tw + 6, y1), color, -1)
        cv2.putText(frame, label, (x1 + 3, y1 - 5), FONT, 0.45, (20, 20, 20), 1, cv2.LINE_AA)

        # Motion vector — shows ByteTrack is estimating velocity, not just matching boxes
        vx, vy = obj.velocity
        if abs(vx) > 0.4 or abs(vy) > 0.4:
            cx, cy = int(obj.center[0]), int(obj.center[1])
            cv2.arrowedLine(frame, (cx, cy), (int(cx + vx * 6), int(cy + vy * 6)),
                            color, 2, tipLength=0.35)


def draw_panel(frame: np.ndarray, obs, frame_no: int, total: int,
               infer_ms: float, name: str) -> None:
    """Draw the translucent telemetry panel in the top-left corner."""
    rows = [("FRAME", f"{frame_no}/{total if total else '?'}"),
            ("INFERENCE", f"{infer_ms:.0f} ms")]

    if obs is not None:
        rows += [
            ("VEHICLES",  str(obs.vehicle_count)),
            ("MIX",       f"car {obs.cars}  bike {obs.bikes}  bus {obs.buses}  truck {obs.trucks}"),
            ("AVG SPEED", f"{obs.average_speed:.1f} km/h"),
            ("QUEUE",     f"{obs.queue_length} veh"),
            ("DENSITY",   f"{obs.lane_density:.0f} %"),
            ("LOS",       obs.los),
            ("CONFIDENCE", f"{obs.confidence * 100:.0f} %"),
        ]
        if obs.incidents:
            rows.append(("INCIDENTS", ", ".join(obs.incidents[:2])))
    else:
        rows.append(("STATUS", "warming up observation window..."))

    pad, line_h = 14, 24
    w = 430
    h = pad * 2 + line_h * (len(rows) + 1)

    overlay = frame.copy()
    cv2.rectangle(overlay, (16, 16), (16 + w, 16 + h), (18, 18, 22), -1)
    cv2.addWeighted(overlay, 0.78, frame, 0.22, 0, frame)
    cv2.rectangle(frame, (16, 16), (16 + w, 16 + h), (70, 70, 80), 1)

    y = 16 + pad + 18
    cv2.putText(frame, f"URBANPULSE AI  |  {name}", (16 + pad, y),
                FONT, 0.52, (255, 210, 120), 1, cv2.LINE_AA)
    y += line_h

    for key, val in rows:
        cv2.putText(frame, key, (16 + pad, y), FONT, 0.42, (150, 150, 160), 1, cv2.LINE_AA)
        color = LOS_COLORS.get(val, (235, 235, 240)) if key == "LOS" else (235, 235, 240)
        cv2.putText(frame, str(val), (16 + pad + 120, y), FONT, 0.46, color, 1, cv2.LINE_AA)
        y += line_h


def main() -> int:
    ap = argparse.ArgumentParser(description="Render an annotated traffic video.")
    ap.add_argument("--source", required=True, help="Input video file")
    ap.add_argument("--output", default="outputs/annotated.mp4", help="Output MP4")
    ap.add_argument("--name", default="SG Highway Junction", help="Intersection label")
    ap.add_argument("--model", default="datasets/models/yolo11n.pt")
    ap.add_argument("--device", default="cpu", help="cpu or cuda")
    ap.add_argument("--conf", type=float, default=0.30)
    ap.add_argument("--imgsz", type=int, default=960, help="YOLO inference size")
    ap.add_argument("--width", type=int, default=1280)
    ap.add_argument("--height", type=int, default=720)
    ap.add_argument("--window", type=int, default=20, help="Observation window (frames)")
    ap.add_argument("--max-frames", type=int, default=450, help="0 processes the whole clip")
    ap.add_argument("--lanes", type=int, default=6)
    args = ap.parse_args()

    src = Path(args.source)
    if not src.exists():
        print(f"ERROR: source not found: {src}", file=sys.stderr)
        return 1

    total = int(cv2.VideoCapture(str(src)).get(cv2.CAP_PROP_FRAME_COUNT))
    limit = args.max_frames if args.max_frames > 0 else total

    vcfg = VisionConfig(
        model_path=args.model,
        device=args.device,
        confidence_threshold=args.conf,
        imgsz=args.imgsz,
        frame_width=args.width,
        frame_height=args.height,
    )
    icfg = IntersectionConfig(
        name=args.name,
        source_type="file",
        source_path=str(src),
        lane_count=args.lanes,
        stop_line_y=int(args.height * 0.75),
    )

    print(f"Loading {args.model} on {args.device} ...")
    model = ModelLoader(vcfg.model_path, vcfg.device).model
    if model is None:
        print("ERROR: YOLO model failed to load — cannot run real detection.", file=sys.stderr)
        return 1

    pipeline = VisionPipeline(icfg, model=model, vision_config=vcfg)
    if pipeline._source.is_synthetic:
        print("ERROR: video source fell back to synthetic mode.", file=sys.stderr)
        return 1

    observer = ObservationEngine(intersection_config=icfg, window_size=args.window)

    out_path = Path(args.output)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    writer = cv2.VideoWriter(str(out_path), cv2.VideoWriter_fourcc(*"mp4v"),
                             25.0, (args.width, args.height))

    print(f"Rendering {limit} frames at {args.width}x{args.height}, imgsz={args.imgsz} ...")

    peak = 0
    seen_ids: set[int] = set()
    infer_times: list[float] = []
    los_tally: dict[str, int] = {}
    t_start = time.perf_counter()
    n = 0

    while n < limit:
        ok, frame = pipeline.source.read_frame()
        if not ok or frame is None:
            break

        result = pipeline.process_frame(frame)
        if result is None:
            break
        n += 1

        observer.push_frame(result)
        obs = observer.observe_now() if n >= min(args.window, 8) else None

        draw_tracks(frame, result.tracked_objects)
        draw_panel(frame, obs, n, limit, result.processing_stats.inference_time_ms, args.name)
        writer.write(frame)

        peak = max(peak, len(result.tracked_objects))
        seen_ids.update(o.track_id for o in result.tracked_objects)
        infer_times.append(result.processing_stats.inference_time_ms)
        if obs is not None:
            los_tally[obs.los] = los_tally.get(obs.los, 0) + 1

        if n % 50 == 0:
            print(f"  {n}/{limit} frames | {len(result.tracked_objects)} tracked "
                  f"| {result.processing_stats.inference_time_ms:.0f} ms")

    writer.release()
    pipeline.release()

    elapsed = time.perf_counter() - t_start
    mean_ms = sum(infer_times) / len(infer_times) if infer_times else 0.0

    print("\n" + "=" * 58)
    print(f"  Frames processed      {n}")
    print(f"  Unique vehicles (IDs) {len(seen_ids)}")
    print(f"  Peak simultaneous     {peak}")
    print(f"  Mean inference        {mean_ms:.0f} ms  ({1000 / mean_ms if mean_ms else 0:.1f} FPS)")
    print(f"  Wall clock            {elapsed:.1f} s")
    if los_tally:
        print(f"  LOS distribution      {dict(sorted(los_tally.items()))}")
    print(f"  Output                {out_path.resolve()}")
    print("=" * 58)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
