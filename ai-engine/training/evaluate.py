"""
=============================================
TRAINING: evaluate.py
Measures the pretrained baseline against the fine-tuned model, same images,
same metric. Produces the before/after number.
=============================================

Why this is not a one-liner
---------------------------
The baseline checkpoint predicts 80 COCO classes; the fine-tuned one predicts 4.
Pointing `val()` at the same data.yaml for both would silently compare different
label spaces and report nonsense. So this script builds a throwaway COCO-indexed
copy of the validation labels (0,1,2,3 -> 2,3,5,7) and scores the baseline
against that, restricted to the four vehicle classes. Both models are then
measured on identical images with identical ground truth.

READ THIS BEFORE QUOTING THE RESULT
-----------------------------------
If the labels are still the raw output of prepare_dataset.py, the baseline is
being graded against its own predictions and will score near-perfectly, while
the fine-tuned model can only look worse. The comparison means nothing until a
human has corrected the labels. The script warns if it looks like that happened.

Usage
-----
    python -I evaluate.py --finetuned ../runs/detect/traffic_finetune/weights/best.pt
"""

from __future__ import annotations

import argparse
import shutil
import tempfile
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent          # ai-engine/
DEFAULT_DATA = ROOT / "datasets" / "traffic" / "data.yaml"
DEFAULT_BASELINE = ROOT / "datasets" / "models" / "yolo11n.pt"

# Local contiguous id -> COCO id. Inverse of the map in prepare_dataset.py.
LOCAL_TO_COCO = {0: 2, 1: 3, 2: 5, 3: 7}
VEHICLE_COCO_IDS = sorted(LOCAL_TO_COCO.values())


def build_coco_indexed_copy(data_cfg: dict, data_yaml: Path, names: dict, dest: Path) -> Path:
    """Copy the val split with labels renumbered into COCO's id space."""
    base = Path(data_cfg.get("path") or data_yaml.parent)
    val_images = base / data_cfg["val"]
    val_labels = Path(str(val_images).replace("images", "labels"))

    img_out = dest / "images" / "val"
    lbl_out = dest / "labels" / "val"
    img_out.mkdir(parents=True, exist_ok=True)
    lbl_out.mkdir(parents=True, exist_ok=True)

    for img in sorted(val_images.iterdir()):
        if img.suffix.lower() not in {".jpg", ".jpeg", ".png"}:
            continue
        shutil.copy2(img, img_out / img.name)

        src_lbl = val_labels / f"{img.stem}.txt"
        lines = []
        if src_lbl.exists():
            for line in src_lbl.read_text(encoding="utf-8").splitlines():
                parts = line.split()
                if len(parts) != 5:
                    continue
                local_id = int(parts[0])
                if local_id not in LOCAL_TO_COCO:
                    continue
                lines.append(" ".join([str(LOCAL_TO_COCO[local_id]), *parts[1:]]))
        (lbl_out / f"{img.stem}.txt").write_text("\n".join(lines), encoding="utf-8")

    out_yaml = dest / "data.yaml"
    out_yaml.write_text(
        f"path: {dest.as_posix()}\n"
        "train: images/val\n"
        "val: images/val\n"
        f"nc: {len(names)}\n"
        f"names: {[names[i] for i in range(len(names))]}\n",
        encoding="utf-8")
    return out_yaml


def row(label: str, m) -> str:
    b = m.box
    return f"{label:<22} {b.map50:>8.3f} {b.map:>10.3f} {b.mp:>11.3f} {b.mr:>8.3f}"


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--finetuned", required=True, help="Path to best.pt from train.py")
    ap.add_argument("--baseline", default=str(DEFAULT_BASELINE))
    ap.add_argument("--data", default=str(DEFAULT_DATA))
    ap.add_argument("--imgsz", type=int, default=640)
    ap.add_argument("--device", default="cpu")
    args = ap.parse_args()

    data_yaml = Path(args.data)
    finetuned = Path(args.finetuned)
    for p, what in ((data_yaml, "dataset config"), (finetuned, "fine-tuned weights")):
        if not p.exists():
            raise SystemExit(f"Missing {what}: {p}")

    from ultralytics import YOLO

    data_cfg = yaml.safe_load(data_yaml.read_text(encoding="utf-8"))
    unreviewed = data_yaml.parent / "LABELS_UNREVIEWED"

    print("Scoring baseline (pretrained COCO, vehicle classes only)")
    baseline = YOLO(args.baseline)
    with tempfile.TemporaryDirectory(prefix="yolo_eval_") as tmp:
        coco_yaml = build_coco_indexed_copy(data_cfg, data_yaml, baseline.names, Path(tmp))
        base_m = baseline.val(data=str(coco_yaml), imgsz=args.imgsz, device=args.device,
                              classes=VEHICLE_COCO_IDS, verbose=False, plots=False)

    print("\nScoring fine-tuned model")
    tuned_m = YOLO(str(finetuned)).val(data=str(data_yaml), imgsz=args.imgsz,
                                       device=args.device, verbose=False, plots=False)

    print("\n" + "=" * 64)
    print(f"{'MODEL':<22} {'mAP@50':>8} {'mAP@50-95':>10} {'PRECISION':>11} {'RECALL':>8}")
    print("-" * 64)
    print(row("pretrained (COCO)", base_m))
    print(row("fine-tuned", tuned_m))
    print("-" * 64)
    d50 = tuned_m.box.map50 - base_m.box.map50
    d95 = tuned_m.box.map - base_m.box.map
    print(f"{'delta':<22} {d50:>+8.3f} {d95:>+10.3f}")
    print("=" * 64)

    if unreviewed.exists():
        print("\n" + "!" * 64)
        print("DO NOT QUOTE THESE NUMBERS.")
        print("!" * 64)
        print(f"{unreviewed} still exists, so the labels are still the raw")
        print("drafts from prepare_dataset.py. The baseline is being scored against")
        print("its own predictions, which measures nothing.")
        print("\nCorrect the annotations, delete that file, then re-run.")
    elif d50 < 0:
        print("\nThe fine-tuned model scored WORSE. Usually too few epochs, too small a")
        print("dataset, or inconsistent labelling. Report it honestly or fix it -- a")
        print("negative result you can explain is worth more than a number you can't.")


if __name__ == "__main__":
    main()
