"""
UrbanPulse AI — Main Entry Point
===================================
CLI for running the full Phase 2 + Phase 3 AI Engine.

Usage:
    # Run all 4 intersections (from intersections.yaml)
    python main.py

    # Run a single intersection by name
    python main.py --intersection "SG Highway Junction"

    # Run on a custom video file
    python main.py --source file --path datasets/videos/custom.mp4 --name "Test Site"

    # Control observation window size
    python main.py --window 60

    # Limit to N frames (useful for testing)
    python main.py --frames 50

    # Save CityState output to JSON file
    python main.py --output outputs/citystate.json

    # Enable debug logging
    python main.py --debug
"""

from __future__ import annotations

import argparse
import json
import logging
import os
import sys
import time
from pathlib import Path
from typing import Dict, List, Optional

# ── Ensure ai-engine root is on PYTHONPATH ─────────────────────────────────
sys.path.insert(0, str(Path(__file__).parent))

from shared.schemas.observation import CityState, DetectionResult, ObservationResult
from understanding.city_state_aggregator import CityStateAggregator
from understanding.observation_engine import ObservationEngine
from vision.camera_manager import CameraManager
from vision.config import IntersectionConfig, VisionConfig


# ─────────────────────────────────────────────────────────────────────────────
# Logging setup
# ─────────────────────────────────────────────────────────────────────────────

def setup_logging(debug: bool = False) -> None:
    level = logging.DEBUG if debug else logging.INFO
    logging.basicConfig(
        level=level,
        format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
        datefmt="%H:%M:%S",
    )
    # Suppress noisy third-party loggers
    for lib in ("ultralytics", "supervision", "PIL"):
        logging.getLogger(lib).setLevel(logging.WARNING)


# ─────────────────────────────────────────────────────────────────────────────
# CLI Arguments
# ─────────────────────────────────────────────────────────────────────────────

def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="UrbanPulse AI Engine — Phase 2 + Phase 3",
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument(
        "--config",
        default="config/intersections.yaml",
        help="Path to intersections YAML (default: config/intersections.yaml)",
    )
    parser.add_argument(
        "--intersection",
        default=None,
        help="Run only a specific intersection by name",
    )
    parser.add_argument(
        "--source",
        choices=["file", "webcam", "rtsp"],
        default=None,
        help="Override source type (used with --path and --name)",
    )
    parser.add_argument(
        "--path",
        default=None,
        help="Source path (video file, webcam index, RTSP URL)",
    )
    parser.add_argument(
        "--name",
        default="Custom Intersection",
        help="Name for single-source mode",
    )
    parser.add_argument(
        "--window",
        type=int,
        default=30,
        help="Observation window size in frames (default: 30)",
    )
    parser.add_argument(
        "--frames",
        type=int,
        default=None,
        help="Stop after this many frames per intersection (default: unlimited)",
    )
    parser.add_argument(
        "--output",
        default=None,
        help="Save final CityState JSON to this file path",
    )
    parser.add_argument(
        "--device",
        default="cpu",
        choices=["cpu", "cuda"],
        help="Inference device (default: cpu)",
    )
    parser.add_argument(
        "--debug",
        action="store_true",
        help="Enable debug logging",
    )
    return parser.parse_args()


# ─────────────────────────────────────────────────────────────────────────────
# Pretty Print
# ─────────────────────────────────────────────────────────────────────────────

def print_observation(obs: ObservationResult, prefix: str = "") -> None:
    LOS_LABEL = {
        "A": "Free flow", "B": "Stable", "C": "Moderate",
        "D": "Heavy", "E": "At capacity", "F": "Breakdown"
    }
    incidents_str = ", ".join(obs.incidents) if obs.incidents else "None"
    label = LOS_LABEL.get(obs.los, obs.los)
    print(
        f"  {prefix}├─ {obs.intersection:<28} "
        f"LOS: {obs.los} ({label:<12}) | "
        f"Speed: {obs.average_speed:5.1f} km/h | "
        f"Queue: {obs.queue_length:3d} | "
        f"Vehicles: {obs.vehicle_count:4d} | "
        f"Incidents: {incidents_str}"
    )


def print_city_state(city_state: CityState) -> None:
    sep = "─" * 90
    print(f"\n{sep}")
    print(f"  🏙  AHMEDABAD — CityState  [{city_state.timestamp}]")
    print(sep)
    print(f"  Health Score : {city_state.city_health_score:.1f} / 100")
    print(f"  Total Vehicles : {city_state.total_vehicles}")
    print(f"  Avg City Speed : {city_state.average_city_speed_kmh:.1f} km/h")
    critical = city_state.critical_intersections
    print(f"  Critical       : {', '.join(critical) if critical else 'None'}")
    print(f"\n  Intersections:")
    for snap in city_state.intersections:
        print_observation(snap.observation)

    print(f"\n  Processing Stats:")
    for name, s in city_state.processing_stats.items():
        print(
            f"    {name:<28} "
            f"YOLO: {s.inference_time_ms:5.1f}ms | "
            f"Track: {s.tracking_time_ms:4.1f}ms | "
            f"Understanding: {s.understanding_time_ms:4.1f}ms | "
            f"Total: {s.total_time_ms:5.1f}ms | "
            f"FPS: {s.fps:.1f}"
        )
    print(sep)


# ─────────────────────────────────────────────────────────────────────────────
# Main runner
# ─────────────────────────────────────────────────────────────────────────────

def run(args: argparse.Namespace) -> Optional[CityState]:
    logger = logging.getLogger("main")

    # ── Build CameraManager ────────────────────────────────────────────────
    vision_config = VisionConfig(device=args.device)

    if args.source and args.path:
        # Single-source mode
        camera_manager = CameraManager.from_single(
            name=args.name,
            source_type=args.source,
            source_path=args.path,
            vision_config=vision_config,
        )
    else:
        # Multi-intersection mode from YAML
        camera_manager = CameraManager.from_yaml(
            yaml_path=args.config,
            vision_config=vision_config,
        )

    # ── Filter to single intersection if requested ─────────────────────────
    names = camera_manager.intersection_names
    if args.intersection:
        if args.intersection not in names:
            logger.error(f"Intersection '{args.intersection}' not found. Available: {names}")
            return None
        names = [args.intersection]

    # ── Build one ObservationEngine per intersection ───────────────────────
    configs = camera_manager.configs
    obs_engines: Dict[str, ObservationEngine] = {}
    for name in names:
        cfg = configs.get(name)
        if cfg:
            obs_engines[name] = ObservationEngine(
                intersection_config=cfg,
                window_size=args.window,
            )

    # ── Build CityStateAggregator ──────────────────────────────────────────
    aggregator = CityStateAggregator(list(configs.values()))

    logger.info(f"Starting observation loop | window={args.window} | device={args.device}")

    frame_count = 0
    last_city_state: Optional[CityState] = None
    last_observations: Dict[str, ObservationResult] = {}

    try:
        # ── Main frame loop ────────────────────────────────────────────────
        keep_running = True
        while keep_running:
            if args.frames and frame_count >= args.frames:
                break

            any_active = False

            for name in names:
                pipeline = camera_manager.get_pipeline(name)
                engine   = obs_engines.get(name)
                if pipeline is None or engine is None:
                    continue

                detection: Optional[DetectionResult] = pipeline.process_next_frame()
                if detection is None:
                    continue

                any_active = True
                obs: Optional[ObservationResult] = engine.push_frame(detection)

                if obs is not None:
                    last_observations[name] = obs
                    aggregator.update(name, obs, obs.processing_stats)
                    last_city_state = aggregator.emit()

            frame_count += 1

            if not any_active:
                logger.info("All sources exhausted.")
                break

            # Print latest CityState every ~30 frames
            if last_city_state and frame_count % 30 == 0:
                print_city_state(last_city_state)

    except KeyboardInterrupt:
        logger.info("Interrupted by user.")

    finally:
        camera_manager.release_all()

    # ── Final output ───────────────────────────────────────────────────────
    if last_city_state:
        print("\n" + "═" * 90)
        print("  FINAL CityState")
        print("═" * 90)
        print_city_state(last_city_state)

        if args.output:
            out_path = Path(args.output)
            out_path.parent.mkdir(parents=True, exist_ok=True)
            with open(out_path, "w", encoding="utf-8") as f:
                json.dump(last_city_state.to_dict(), f, indent=2)
            print(f"\n  Saved to: {out_path.resolve()}")
    else:
        # If window never filled, force one observation now
        if obs_engines:
            for name, engine in obs_engines.items():
                obs = engine.observe_now()
                if obs:
                    last_observations[name] = obs
                    aggregator.update(name, obs, obs.processing_stats)
            last_city_state = aggregator.emit()
            if last_city_state:
                print_city_state(last_city_state)

    return last_city_state


# ─────────────────────────────────────────────────────────────────────────────

if __name__ == "__main__":
    args = parse_args()
    setup_logging(args.debug)
    city_state = run(args)
    sys.exit(0 if city_state else 1)
