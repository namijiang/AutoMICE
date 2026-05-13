# Changelog

All notable changes to AutoMICE are documented in this file. The format is
loosely based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/).

## [1.0.0] - 2024

Initial public release accompanying the publication:

> Jiang L, Xu D, Xu Q, Chatziioannou A, Iwamoto KS, Hui S, Sheng K.
> *Robust Automated Mouse Micro-CT Segmentation Using Swin UNEt TRansformers.*
> Bioengineering, 2024. https://doi.org/10.3390/bioengineering11121255

Highlights:

- 8-class Swin UNETR (`feature_size=36`) trained on mouse micro-CT.
- One-command CLI (`automice --data ... --results ...`) and matching
  Docker image (`automice:latest`).
- Pretrained weights `model.pt` and prebuilt image
  `automice-image.tar.gz` distributed via the Hugging Face model repo
  [`namijiang98/AutoMICE`](https://huggingface.co/namijiang98/AutoMICE)
  (no Docker Hub account required).
- Lightweight Gradio demo on
  [`namijiang98/AutoMICE` Space](https://huggingface.co/spaces/namijiang98/AutoMICE).
