"""
=============================================
TRAINING: train.py
Fine-tunes YOLO11n on the prepared traffic dataset.
=============================================

Starts from the pretrained COCO checkpoint rather than random weights. With a
dataset this small (a few hundred images) training from scratch would overfit
immediately; transfer learning from COCO is what makes a set this size viable
at all.

Usage
-----
    python -I train.py                          # 50 epochs, CPU-safe defaults
    python -I train.py --epochs 100 --batch 8
    python -I train.py --freeze 10              # freeze backbone, train head only

Output
------
    runs/detect/<name>/weights/best.pt      <- the fine-tuned model
    runs/detect/<name>/results.csv          <- per-epoch metrics
    runs/detect/<name>/*.png                <- PR curve, confusion matrix
"""

from __future__ import annotations

import argparse
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent          # ai-engine/
DEFAULT_DATA = ROOT / "datasets" / "traffic" / "data.yaml"
DEFAULT_WEIGHTS = ROOT / "datasets" / "models" / "yolo11n.pt"


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--data", default=str(DEFAULT_DATA))
    ap.add_argument("--weights", default=str(DEFAULT_WEIGHTS),
                    help="Starting checkpoint. Transfer learning from COCO.")
    ap.add_argument("--epochs", type=int, default=50)
    ap.add_argument("--imgsz", type=int, default=640)
    ap.add_argument("--batch", type=int, default=4,
                    help="Keep this small on CPU -- 4 is about what 16GB RAM tolerates.")
    ap.add_argument("--device", default="cpu", help="'cpu', or '0' for the first CUDA device.")
    ap.add_argument("--freeze", type=int, default=None,
                    help="Freeze the first N layers. --freeze 10 trains only the detection "
                         "head: much faster, and usually the right call when the new classes "
                         "are ones COCO already knows.")
    ap.add_argument("--patience", type=int, default=15,
                    help="Stop if val mAP has not improved for this many epochs.")
    ap.add_argument("--name", default="traffic_finetune")
    args = ap.parse_args()

    data_path = Path(args.data)
    if not data_path.exists():
        raise SystemExit(
            f"No dataset config at {data_path}\n"
            "Run this first:  python -I training/prepare_dataset.py")

    from ultralytics import YOLO

    print(f"Base weights : {args.weights}")
    print(f"Dataset      : {data_path}")
    print(f"Epochs       : {args.epochs}   batch {args.batch}   imgsz {args.imgsz}")
    print(f"Device       : {args.device}")
    if args.device == "cpu":
        print("\nNote: CPU training. Expect minutes-per-epoch, not seconds.\n")

    model = YOLO(args.weights)
    kwargs = dict(
        data=str(data_path),
        epochs=args.epochs,
        imgsz=args.imgsz,
        batch=args.batch,
        device=args.device,
        patience=args.patience,
        name=args.name,
        project=str(ROOT / "runs" / "detect"),
        exist_ok=True,
        plots=True,
    )
    if args.freeze is not None:
        kwargs["freeze"] = args.freeze

    results = model.train(**kwargs)

    out = Path(results.save_dir)
    print("\n" + "=" * 58)
    print("TRAINING COMPLETE")
    print("=" * 58)
    print(f"Run dir     : {out}")
    print(f"Best weights: {out / 'weights' / 'best.pt'}")
    print(f"Metrics     : {out / 'results.csv'}")
    print("\nTo measure what the fine-tuning actually bought you:")
    print(f"  python -I training/evaluate.py --finetuned \"{out / 'weights' / 'best.pt'}\"")


if __name__ == "__main__":
    main()
