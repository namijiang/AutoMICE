"""Model factory for AutoMICE.

Builds the Swin UNETR architecture with the exact hyper-parameters used in
the published paper (``test4`` configuration) and loads pretrained weights
that ship with the Docker image (or can be downloaded separately).
"""

from __future__ import annotations

import os
from typing import Optional

import torch
from monai.networks.nets import SwinUNETR


DEFAULT_MODEL_FILENAME = "model.pt"


def build_model(
    in_channels: int = 1,
    out_channels: int = 8,
    feature_size: int = 36,
    img_size: int = 96,
    use_checkpoint: bool = False,
) -> SwinUNETR:
    """Instantiate a Swin UNETR matching the AutoMICE ``test4`` checkpoint."""
    return SwinUNETR(
        img_size=img_size,
        in_channels=in_channels,
        out_channels=out_channels,
        feature_size=feature_size,
        drop_rate=0.0,
        attn_drop_rate=0.0,
        dropout_path_rate=0.0,
        use_checkpoint=use_checkpoint,
    )


def load_weights(
    model: SwinUNETR,
    weights_path: str,
    device: Optional[torch.device] = None,
) -> SwinUNETR:
    """Load ``state_dict`` from ``weights_path`` into ``model``.

    The training pipeline saved checkpoints as ``{"state_dict": ...}``.
    We support both raw ``state_dict`` files and the wrapped variant.
    """
    if not os.path.isfile(weights_path):
        raise FileNotFoundError(
            f"Pretrained weights not found at: {weights_path}. "
            "Either use the official Docker image (which has the weights "
            "baked in) or download model.pt from "
            "https://huggingface.co/namijiang98/AutoMICE  e.g.\n"
            "  hf download namijiang98/AutoMICE model.pt --local-dir ./weights"
        )

    map_location = device if device is not None else torch.device("cpu")
    ckpt = torch.load(weights_path, map_location=map_location)
    state_dict = ckpt["state_dict"] if isinstance(ckpt, dict) and "state_dict" in ckpt else ckpt
    model.load_state_dict(state_dict)
    return model


def resolve_weights_path(weights_arg: Optional[str]) -> str:
    """Pick where the pretrained weights live.

    Search order:
        1. Explicit ``--weights`` CLI argument.
        2. ``AUTOMICE_WEIGHTS`` environment variable.
        3. Default in-container location ``/opt/automice/weights/model.pt``.
        4. Repo-relative ``pretrained_models/model.pt`` (for local dev).
    """
    if weights_arg:
        return weights_arg

    env_path = os.environ.get("AUTOMICE_WEIGHTS")
    if env_path:
        return env_path

    in_container = os.path.join("/opt/automice/weights", DEFAULT_MODEL_FILENAME)
    if os.path.isfile(in_container):
        return in_container

    here = os.path.dirname(os.path.abspath(__file__))
    repo_root = os.path.dirname(here)
    fallback = os.path.join(repo_root, "pretrained_models", DEFAULT_MODEL_FILENAME)
    return fallback
