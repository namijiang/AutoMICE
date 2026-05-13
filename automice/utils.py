"""Generic helpers for AutoMICE: file discovery, resampling, reporting."""

from __future__ import annotations

import os
from typing import Iterable, List, Tuple

import numpy as np
import scipy.ndimage as ndi

from .labels import LABEL_NAMES


NIFTI_EXTENSIONS = (".nii.gz", ".nii")


def list_nifti_files(data_dir: str) -> List[str]:
    """Return all NIfTI files under ``data_dir`` (non-recursive then recursive).

    We first look at the top-level for files; if none are found we recurse
    into subfolders. This keeps the common ``--data /path/to/folder`` case
    fast while still supporting nested datasets.
    """
    if not os.path.isdir(data_dir):
        raise NotADirectoryError(f"Input data directory does not exist: {data_dir}")

    flat: List[str] = []
    for name in sorted(os.listdir(data_dir)):
        full = os.path.join(data_dir, name)
        if os.path.isfile(full) and name.lower().endswith(NIFTI_EXTENSIONS):
            flat.append(full)
    if flat:
        return flat

    nested: List[str] = []
    for root, _, files in os.walk(data_dir):
        for name in sorted(files):
            if name.lower().endswith(NIFTI_EXTENSIONS):
                nested.append(os.path.join(root, name))
    return sorted(nested)


def resample_to_shape(
    volume: np.ndarray,
    target_shape: Tuple[int, int, int],
    order: int = 0,
) -> np.ndarray:
    """Resample a 3D volume to ``target_shape`` using ``scipy.ndimage.zoom``.

    ``order=0`` (nearest neighbour) is used by default because the volume is
    expected to contain integer class labels.
    """
    if volume.shape == tuple(target_shape):
        return volume
    zoom_factors = tuple(t / s for t, s in zip(target_shape, volume.shape))
    return ndi.zoom(volume, zoom_factors, order=order, prefilter=False)


def summarize_labels(seg: np.ndarray) -> List[Tuple[int, str, int]]:
    """Return a sorted list of ``(label, name, voxel_count)`` tuples."""
    values, counts = np.unique(seg, return_counts=True)
    report = []
    for label, count in zip(values.tolist(), counts.tolist()):
        report.append((int(label), LABEL_NAMES.get(int(label), f"label_{label}"), int(count)))
    return report


def make_output_filename(input_path: str, suffix: str = "_seg") -> str:
    """Build ``<stem><suffix>.nii.gz`` for the given input NIfTI path."""
    base = os.path.basename(input_path)
    if base.lower().endswith(".nii.gz"):
        stem = base[: -len(".nii.gz")]
    elif base.lower().endswith(".nii"):
        stem = base[: -len(".nii")]
    else:
        stem = os.path.splitext(base)[0]
    return f"{stem}{suffix}.nii.gz"


def format_report(report: Iterable[Tuple[int, str, int]]) -> str:
    """Pretty-print a label-voxel report for logging."""
    lines = ["Voxel counts per label:"]
    for label, name, count in report:
        lines.append(f"  [{label}] {name:<11s} {count:>12d}")
    return "\n".join(lines)
