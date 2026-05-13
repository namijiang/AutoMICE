"""Preprocessing helpers for AutoMICE.

The model was trained with the following pipeline (``test4`` config):

* Load image with NibabelReader (NIfTI only).
* Add channel dimension.
* Spacing: resample to isotropic 0.2 mm/voxel.
* Intensity windowing: clip to [-1000, 5000] HU and rescale to [0, 1].

This module re-exposes those steps so that they can be reused both by the
command-line entry point and by the Hugging Face demo.
"""

from __future__ import annotations

from monai import transforms


DEFAULT_PIXDIM = (0.2, 0.2, 0.2)
DEFAULT_A_MIN = -1000.0
DEFAULT_A_MAX = 5000.0
DEFAULT_B_MIN = 0.0
DEFAULT_B_MAX = 1.0


def build_test_transform(
    pixdim=DEFAULT_PIXDIM,
    a_min: float = DEFAULT_A_MIN,
    a_max: float = DEFAULT_A_MAX,
    b_min: float = DEFAULT_B_MIN,
    b_max: float = DEFAULT_B_MAX,
):
    """Return the MONAI ``Compose`` transform used at inference time.

    The transform expects a dictionary with key ``"image"`` pointing at a
    NIfTI file on disk. After the transform the dictionary has the same
    key holding a CHWD tensor on CPU.
    """
    return transforms.Compose(
        [
            transforms.LoadImaged(keys=["image"], reader="NibabelReader"),
            transforms.AddChanneld(keys=["image"]),
            transforms.Spacingd(
                keys="image",
                pixdim=pixdim,
                mode="bilinear",
            ),
            transforms.ScaleIntensityRanged(
                keys=["image"],
                a_min=a_min,
                a_max=a_max,
                b_min=b_min,
                b_max=b_max,
                clip=True,
            ),
            transforms.ToTensord(keys=["image"]),
        ]
    )
