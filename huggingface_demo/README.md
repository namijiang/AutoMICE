---
title: AutoMICE
emoji: 🐭
colorFrom: indigo
colorTo: pink
sdk: gradio
sdk_version: "4.36.1"
app_file: app.py
pinned: false
license: apache-2.0
short_description: Automated mouse micro-CT multi-organ segmentation (Swin UNETR).
models:
  - namijiang98/AutoMICE
---

# AutoMICE — Online Demo

This Hugging Face Space hosts a lightweight Gradio demo for
[AutoMICE](https://github.com/namijiang/AutoMICE), the open-source
release accompanying:

> **Robust Automated Mouse Micro-CT Segmentation Using Swin UNEt TRansformers**
> Lu Jiang, Di Xu, Qifan Xu, Arion Chatziioannou, Keisuke S. Iwamoto, Susanta Hui, Ke Sheng.

Upload a mouse micro-CT volume (`.nii` / `.nii.gz`) and the demo will return
a multi-organ segmentation in NIfTI format together with axial / coronal /
sagittal slice montages.

## ⚠️ About this demo

Hugging Face free Spaces only have CPU access, so this demo **downsamples
your input** (default voxel size 0.4 mm and a maximum bounding box of
192 × 192 × 192) to keep inference under a few minutes.

For full-resolution, publication-quality segmentations please use either:

- the official Docker image — install with one command:
  ```bash
  git clone https://github.com/namijiang/AutoMICE.git
  cd AutoMICE && ./scripts/install_from_hf.sh
  ```
- or the Python CLI:
  `pip install -e git+https://github.com/namijiang/AutoMICE.git`

## License

Apache 2.0 — see the [LICENSE](https://github.com/namijiang/AutoMICE/blob/main/LICENSE).
