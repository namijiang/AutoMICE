"""Optional DICOM -> NIfTI conversion utility.

AutoMICE only consumes NIfTI volumes. This helper converts a folder that
contains either:

* one DICOM series (a folder full of ``.dcm`` files), or
* multiple subfolders, each holding one series,

into NIfTI files written under ``--output``. The conversion uses MONAI's
``ITKReader``, which itself wraps ITK and supports the most common micro-CT
DICOM variants.

Usage
-----
    python -m automice.dicom_to_nifti --input /path/to/dicoms --output /path/to/nifti
"""

from __future__ import annotations

import argparse
import os
import sys

import nibabel as nib
import numpy as np


def _has_dicom_files(folder: str) -> bool:
    for name in os.listdir(folder):
        lower = name.lower()
        if lower.endswith(".dcm") or lower.endswith(".dicom"):
            return True
    return False


def _convert_series(series_dir: str, output_path: str) -> None:
    try:
        from monai.data import ITKReader
    except ImportError as exc:  # pragma: no cover
        raise RuntimeError(
            "MONAI is required for DICOM conversion. Install with `pip install monai[itk]`."
        ) from exc

    reader = ITKReader()
    img_obj = reader.read(series_dir)
    data, meta = reader.get_data(img_obj)

    affine = meta.get("affine") or meta.get("original_affine")
    if affine is None:
        affine = np.eye(4)
    affine = np.asarray(affine)

    if data.ndim == 4 and data.shape[0] == 1:
        data = data[0]

    nib.save(nib.Nifti1Image(data.astype(np.float32), affine), output_path)
    print(f"[dicom_to_nifti] {series_dir} -> {output_path}")


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="Convert mouse micro-CT DICOM series to NIfTI.")
    parser.add_argument("--input", required=True, type=str, help="Directory with DICOM series.")
    parser.add_argument("--output", required=True, type=str, help="Output directory for NIfTI files.")
    parser.add_argument(
        "--name",
        default=None,
        type=str,
        help="When --input is a single series, override the output filename stem.",
    )
    args = parser.parse_args(argv)

    if not os.path.isdir(args.input):
        print(f"[dicom_to_nifti] Input directory not found: {args.input}", file=sys.stderr)
        return 1

    os.makedirs(args.output, exist_ok=True)

    if _has_dicom_files(args.input):
        stem = args.name or os.path.basename(os.path.abspath(args.input))
        out = os.path.join(args.output, f"{stem}.nii.gz")
        _convert_series(args.input, out)
        return 0

    subdirs = [
        os.path.join(args.input, d)
        for d in sorted(os.listdir(args.input))
        if os.path.isdir(os.path.join(args.input, d))
    ]
    if not subdirs:
        print(
            f"[dicom_to_nifti] No DICOM files or subfolders found under {args.input}",
            file=sys.stderr,
        )
        return 1

    for series_dir in subdirs:
        stem = os.path.basename(series_dir)
        out = os.path.join(args.output, f"{stem}.nii.gz")
        try:
            _convert_series(series_dir, out)
        except Exception as exc:  # pragma: no cover
            print(f"[dicom_to_nifti] Failed on {series_dir}: {exc}", file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
