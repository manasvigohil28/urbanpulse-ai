"""
=============================================
TRAINING: prepare_dataset.py
Builds a YOLO-format dataset from the project's own traffic footage.
=============================================

Model-assisted annotation. Rather than drawing several thousand boxes by hand,
this samples frames from the source videos, runs the pretrained COCO model over
them, and writes its predictions out as YOLO-format label files. Those labels
are a FIRST DRAFT, not ground truth -- the pretrained model misses small and
occluded vehicles and occasionally invents one. The workflow is to open the
output in an annotation tool, fix what is wrong, and only then train.

This is a real and widely used workflow (pre-labelling / model-assisted
annotation). It is honest to describe it as such. It is NOT honest to describe
the raw output as a hand-annotated dataset, because it isn't one.

Usage
-----
    python -I prepare_dataset.py                      # defaults, both videos
    python -I prepare_dataset.py --every 15 --limit 400
    python -I prepare_dataset.py --no-prelabel        # blank labels, annotate from scratch

Output
------
    datasets/traffic/
        data.yaml
        images/train/*.jpg   labels/train/*.txt
        images/val/*.jpg     labels/val/*.txt
"""

from __future__ import annotations

import argparse
import random
import shutil
from pathlib import Path

import cv2

# The four COCO classes that matter for traffic, remapped to a contiguous
# 0..3 range. Keeping them contiguous is a YOLO requirement, not a preference.
COCO_TO_LOCAL = {
    2: 0,   # car
    3: 1,   # motorcycle
    5: 2,   # bus
    7: 3,   # truck
}
CLASS_NAMES = ["car", "motorcycle", "bus", "truck"]

ROOT = Path(__file__).resolve().parent.parent          # ai-engine/
DEFAULT_VIDEOS = [
    ROOT / "datasets" / "videos" / "vehicles.mp4",
    ROOT / "datasets" / "videos" / "vehicles-2.mp4",
]
OUT_ROOT = ROOT / "datasets" / "traffic"


def sample_frames(video: Path, every: int, limit: int) -> list:
    """Pull every Nth frame out of a video, up to `limit` frames."""
    cap = cv2.VideoCapture(str(video))
    if not cap.isOpened():
        raise SystemExit(f"Could not open video: {video}")

    frames, idx = [], 0
    while len(frames) < limit:
        ok, frame = cap.read()
        if not ok:
            break
        if idx % every == 0:
            frames.append((idx, frame))
        idx += 1
    cap.release()
    print(f"  {video.name}: sampled {len(frames)} frames from {idx} read")
    return frames


def to_yolo_line(cls_id: int, box, width: int, height: int) -> str:
    """xyxy pixel box -> `cls cx cy w h`, all normalised 0-1."""
    x1, y1, x2, y2 = box
    cx = ((x1 + x2) / 2) / width
    cy = ((y1 + y2) / 2) / height
    bw = (x2 - x1) / width
    bh = (y2 - y1) / height
    return f"{cls_id} {cx:.6f} {cy:.6f} {bw:.6f} {bh:.6f}"


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--videos", nargs="*", default=None,
                    help="Video paths. Defaults to the project's two traffic clips.")
    ap.add_argument("--every", type=int, default=20,
                    help="Sample every Nth frame. Consecutive frames are near-duplicates "
                         "and add annotation work without adding information.")
    ap.add_argument("--limit", type=int, default=150, help="Max frames per video.")
    ap.add_argument("--val-split", type=float, default=0.2, help="Fraction held out for validation.")
    ap.add_argument("--model", default=str(ROOT / "datasets" / "models" / "yolo11n.pt"))
    ap.add_argument("--conf", type=float, default=0.35,
                    help="Confidence floor for pre-labels. Higher = fewer false boxes to "
                         "delete, more missed vehicles to draw.")
    ap.add_argument("--imgsz", type=int, default=960)
    ap.add_argument("--no-prelabel", action="store_true",
                    help="Write empty label files and annotate from scratch.")
    ap.add_argument("--seed", type=int, default=0)
    args = ap.parse_args()

    videos = [Path(v) for v in args.videos] if args.videos else DEFAULT_VIDEOS
    missing = [v for v in videos if not v.exists()]
    if missing:
        raise SystemExit("Missing video(s):\n  " + "\n  ".join(str(m) for m in missing))

    print("Sampling frames")
    collected = []
    for v in videos:
        for idx, frame in sample_frames(v, args.every, args.limit):
            collected.append((f"{v.stem}_{idx:06d}", frame))

    if not collected:
        raise SystemExit("No frames sampled -- check --every / --limit.")

    model = None
    if not args.no_prelabel:
        from ultralytics import YOLO
        print(f"\nLoading {args.model} for pre-labelling")
        model = YOLO(args.model)

    random.seed(args.seed)
    random.shuffle(collected)
    n_val = max(1, int(len(collected) * args.val_split))
    splits = {"val": collected[:n_val], "train": collected[n_val:]}

    if OUT_ROOT.exists():
        shutil.rmtree(OUT_ROOT)
    for split in splits:
        (OUT_ROOT / "images" / split).mkdir(parents=True, exist_ok=True)
        (OUT_ROOT / "labels" / split).mkdir(parents=True, exist_ok=True)

    print()
    total_boxes = 0
    for split, items in splits.items():
        for name, frame in items:
            h, w = frame.shape[:2]
            cv2.imwrite(str(OUT_ROOT / "images" / split / f"{name}.jpg"), frame)

            lines = []
            if model is not None:
                res = model.predict(frame, conf=args.conf, imgsz=args.imgsz, verbose=False)[0]
                for box in res.boxes:
                    coco_id = int(box.cls.item())
                    if coco_id not in COCO_TO_LOCAL:
                        continue
                    xyxy = box.xyxy[0].tolist()
                    lines.append(to_yolo_line(COCO_TO_LOCAL[coco_id], xyxy, w, h))
            total_boxes += len(lines)
            (OUT_ROOT / "labels" / split / f"{name}.txt").write_text(
                "\n".join(lines), encoding="utf-8")
        print(f"  {split}: {len(items)} images")

    data_yaml = OUT_ROOT / "data.yaml"
    data_yaml.write_text(
        "# Generated by training/prepare_dataset.py\n"
        f"path: {OUT_ROOT.as_posix()}\n"
        "train: images/train\n"
        "val: images/val\n"
        f"nc: {len(CLASS_NAMES)}\n"
        f"names: {CLASS_NAMES}\n",
        encoding="utf-8")

    # Deterministic marker that these labels are machine-generated and unreviewed.
    # evaluate.py refuses to report a comparison while this file exists, because
    # scoring the baseline against its own predictions measures nothing. Guessing
    # from the mAP value does NOT work: a smoke run scored the uncorrected
    # baseline at 0.826, well under any plausible threshold.
    marker = OUT_ROOT / "LABELS_UNREVIEWED"
    if model is not None:
        marker.write_text(
            "These labels were generated by " + Path(args.model).name + ", not by a human.\n"
            "Correct them in an annotation tool, then DELETE this file.\n"
            "evaluate.py will not report a baseline comparison while it exists.\n",
            encoding="utf-8")

    print(f"\nDataset  : {OUT_ROOT}")
    print(f"Config   : {data_yaml}")
    print(f"Images   : {len(collected)}  ({len(splits['train'])} train / {len(splits['val'])} val)")
    print(f"Pre-boxes: {total_boxes}" + ("  (DRAFT -- correct these before training)"
                                         if model else "  (none, --no-prelabel)"))
    if model:
        print("\nNext: open datasets/traffic in an annotation tool, correct the boxes,")
        print("      then run:  python -I training/train.py")


if __name__ == "__main__":
    main()
