"""AutoMICE inference CLI.

Usage
-----
    automice --data /path/to/inputs --results /path/to/outputs

The script walks ``--data`` for ``*.nii.gz`` / ``*.nii`` files, runs Swin
UNETR sliding-window inference for each volume with the exact configuration
used in the published paper (``test4``), and writes one segmentation file
per input volume to ``--results``.

Inside the official Docker image the typical invocation is::

    docker run --gpus all \
        -v /host/inputs:/data \
        -v /host/outputs:/results \
        automice:latest \
        --data /data --results /results

References
----------
Jiang L, Xu D, Xu Q, Chatziioannou A, Iwamoto KS, Hui S, Sheng K.
Robust Automated Mouse Micro-CT Segmentation Using Swin UNEt TRansformers.
"""

from __future__ import annotations

import argparse
import os
import sys
import time
from typing import List

import nibabel as nib
import numpy as np
import torch
from monai.inferers import sliding_window_inference

from .labels import LABEL_NAMES
from .model import build_model, load_weights, resolve_weights_path
from .preprocess import build_test_transform
from .utils import (
    format_report,
    list_nifti_files,
    make_output_filename,
    resample_to_shape,
    summarize_labels,
)


def build_arg_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="automice",
        description=(
            "AutoMICE - Automated Micro-CT Imaging Contouring Engine. "
            "Runs Swin UNETR multi-organ segmentation on mouse micro-CT "
            "NIfTI volumes."
        ),
    )
    parser.add_argument(
        "--data",
        required=True,
        type=str,
        help="Input directory containing one or more .nii / .nii.gz volumes.",
    )
    parser.add_argument(
        "--results",
        required=True,
        type=str,
        help="Output directory where segmentation NIfTI files will be written.",
    )
    parser.add_argument(
        "--weights",
        default=None,
        type=str,
        help=(
            "Path to the pretrained Swin UNETR weights (test4). If omitted, "
            "AutoMICE looks at $AUTOMICE_WEIGHTS, then "
            "/opt/automice/weights/model.pt, then ./pretrained_models/model.pt."
        ),
    )
    parser.add_argument(
        "--device",
        default="auto",
        choices=["auto", "cuda", "cpu"],
        help="Inference device. 'auto' picks CUDA when available.",
    )
    parser.add_argument(
        "--feature_size",
        default=36,
        type=int,
        help="Swin UNETR feature size (paper checkpoint = 36).",
    )
    parser.add_argument("--in_channels", default=1, type=int)
    parser.add_argument(
        "--out_channels",
        default=8,
        type=int,
        help="Number of output classes (background + 7 organs).",
    )
    parser.add_argument("--roi_x", default=128, type=int)
    parser.add_argument("--roi_y", default=128, type=int)
    parser.add_argument("--roi_z", default=128, type=int)
    parser.add_argument("--space_x", default=0.2, type=float)
    parser.add_argument("--space_y", default=0.2, type=float)
    parser.add_argument("--space_z", default=0.2, type=float)
    parser.add_argument("--a_min", default=-1000.0, type=float)
    parser.add_argument("--a_max", default=5000.0, type=float)
    parser.add_argument("--b_min", default=0.0, type=float)
    parser.add_argument("--b_max", default=1.0, type=float)
    parser.add_argument(
        "--infer_overlap",
        default=0.8,
        type=float,
        help="Sliding-window overlap (paper checkpoint = 0.8).",
    )
    parser.add_argument(
        "--sw_batch_size",
        default=4,
        type=int,
        help="Number of ROI windows processed in parallel.",
    )
    parser.add_argument(
        "--suffix",
        default="_seg",
        type=str,
        help="Suffix appended to the input stem when naming the output file.",
    )
    parser.add_argument(
        "--use_checkpoint",
        action="store_true",
        help="Enable gradient checkpointing (saves memory, slightly slower).",
    )
    return parser


def pick_device(choice: str) -> torch.device:
    if choice == "cuda":
        if not torch.cuda.is_available():
            raise RuntimeError("CUDA was requested but is not available.")
        return torch.device("cuda")
    if choice == "cpu":
        return torch.device("cpu")
    return torch.device("cuda" if torch.cuda.is_available() else "cpu")


def _build_decathlon_style_data(files: List[str]):
    """Wrap raw NIfTI paths into the dict format MONAI transforms expect."""
    return [{"image": f} for f in files]


def run(args: argparse.Namespace) -> int:
    files = list_nifti_files(args.data)
    if not files:
        print(f"[automice] No .nii / .nii.gz files found under: {args.data}", file=sys.stderr)
        return 1

    os.makedirs(args.results, exist_ok=True)

    device = pick_device(args.device)
    print(f"[automice] Device: {device}")

    weights_path = resolve_weights_path(args.weights)
    print(f"[automice] Loading weights: {weights_path}")

    model = build_model(
        in_channels=args.in_channels,
        out_channels=args.out_channels,
        feature_size=args.feature_size,
        img_size=96,
        use_checkpoint=args.use_checkpoint,
    )
    model = load_weights(model, weights_path, device=device)
    model.eval()
    model.to(device)

    test_transform = build_test_transform(
        pixdim=(args.space_x, args.space_y, args.space_z),
        a_min=args.a_min,
        a_max=args.a_max,
        b_min=args.b_min,
        b_max=args.b_max,
    )

    print(f"[automice] Found {len(files)} volume(s) in {args.data}")
    label_names_str = ", ".join(f"{i}:{n}" for i, n in LABEL_NAMES.items())
    print(f"[automice] Output classes -> {label_names_str}")

    with torch.no_grad():
        for idx, image_path in enumerate(files, start=1):
            t0 = time.time()
            print(f"\n[automice] ({idx}/{len(files)}) Processing {image_path}")

            original = nib.load(image_path)
            original_affine = original.affine
            original_shape = original.shape

            sample = test_transform({"image": image_path})
            tensor = sample["image"].unsqueeze(0).to(device)
            print(f"[automice]   Resampled input shape (B,C,H,W,D): {tuple(tensor.shape)}")

            logits = sliding_window_inference(
                inputs=tensor,
                roi_size=(args.roi_x, args.roi_y, args.roi_z),
                sw_batch_size=args.sw_batch_size,
                predictor=model,
                overlap=args.infer_overlap,
                mode="gaussian",
            )
            probs = torch.softmax(logits, dim=1).cpu().numpy()
            seg = np.argmax(probs, axis=1).astype(np.uint8)[0]
            print(f"[automice]   Resampled segmentation shape: {seg.shape}")

            seg_orig = resample_to_shape(seg, original_shape, order=0).astype(np.uint8)
            print(f"[automice]   Final segmentation shape: {seg_orig.shape}")

            output_name = make_output_filename(image_path, suffix=args.suffix)
            output_path = os.path.join(args.results, output_name)
            nib.save(nib.Nifti1Image(seg_orig, original_affine), output_path)

            report = summarize_labels(seg_orig)
            print(format_report(report))
            print(f"[automice]   Saved -> {output_path}  ({time.time() - t0:.1f}s)")

    print("\n[automice] Done.")
    return 0


def main(argv=None) -> int:
    parser = build_arg_parser()
    args = parser.parse_args(argv)
    return run(args)


if __name__ == "__main__":
    sys.exit(main())
