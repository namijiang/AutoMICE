# Data Preparation Guide

AutoMICE consumes **3D NIfTI** volumes (`.nii` or `.nii.gz`). This guide
covers the most common input scenarios.

## 1. From NIfTI

Drop the files into a folder and point `--data` at it:

```
inputs/
├── mouse_001.nii.gz
├── mouse_002.nii.gz
└── mouse_003.nii.gz
```

That's it.

If you have nested folders (e.g. one folder per mouse with multiple
acquisitions), AutoMICE will recursively pick up every `*.nii(.gz)`. Output
files keep their original stem and gain a `_seg` suffix.

## 2. From DICOM

Use the bundled helper:

```bash
python -m automice.dicom_to_nifti \
    --input  /path/to/dicom_root \
    --output ./inputs
```

Two layouts are supported:

```
# layout A — one DICOM series in the input folder
dicom_root/
├── IM_0001.dcm
├── IM_0002.dcm
└── ...

# layout B — one subfolder per series
dicom_root/
├── mouse_001/
│   ├── IM_0001.dcm ...
└── mouse_002/
    └── IM_0001.dcm ...
```

The helper uses MONAI's `ITKReader`, which understands most micro-CT DICOM
flavours (e.g. PerkinElmer Quantum FX, Bruker SkyScan, Mediso nanoScan,
Inveon).

## 3. Intensity scale

The model was trained on **Hounsfield Units** clipped to `[-1000, 5000]`. If
your scanner exports raw counts (e.g. 0–4095), apply the scanner-specific
linear calibration **before** running AutoMICE, otherwise the network will
see an out-of-distribution histogram and predictions will be poor.

You can sanity-check the values with:

```python
import nibabel as nib, numpy as np
v = nib.load("inputs/mouse_001.nii.gz").get_fdata()
print(v.min(), np.percentile(v, [1, 50, 99]), v.max())
```

Air should sit near `-1000` and soft tissue around `0`.

## 4. Geometry

AutoMICE does **not** require a specific orientation; the internal
`Spacingd` transform resamples to 0.2 mm isotropic regardless of input
voxel size. However, please ensure:

- the affine matrix is **valid** (non-degenerate; nibabel can load it);
- voxel sizes are recorded in **millimetres** (the standard NIfTI default);
- the scan covers the **trunk** of the mouse (the model only knows about
  bladder/lung/heart/liver/intestine/kidney/spleen).

## 5. Multi-mouse scans

For cage-level scans containing multiple mice, AutoMICE will segment every
visible organ in the volume but will not separate individuals. Crop per
mouse before running if you need per-animal masks.
