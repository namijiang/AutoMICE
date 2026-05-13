################################################################################
# AutoMICE - Automated Micro-CT Imaging Contouring Engine
# Docker image bundling the SwinUNETR test4 checkpoint for one-shot mouse
# micro-CT segmentation.
#
# Build:
#   docker build -t automice:latest .
#
# Run (GPU):
#   docker run --gpus all --rm \
#       -v /host/inputs:/data \
#       -v /host/outputs:/results \
#       automice:latest \
#       --data /data --results /results
#
# Run (CPU only):
#   docker run --rm \
#       -v /host/inputs:/data \
#       -v /host/outputs:/results \
#       automice:latest \
#       --data /data --results /results --device cpu
#
# Distribution model: this project does NOT publish to Docker Hub. The image
# is exported via `docker save` and uploaded to the Hugging Face model repo
# `namijiang98/AutoMICE` as `automice-image.tar.gz`. End-users restore it via
# `docker load`. See scripts/install_from_hf.sh.
################################################################################

FROM pytorch/pytorch:2.0.1-cuda11.7-cudnn8-runtime

LABEL org.opencontainers.image.title="AutoMICE"
LABEL org.opencontainers.image.description="Automated Micro-CT Imaging Contouring Engine for mouse micro-CT segmentation (SwinUNETR)."
LABEL org.opencontainers.image.authors="Lu Jiang"
LABEL org.opencontainers.image.source="https://github.com/namijiang/AutoMICE"
LABEL org.opencontainers.image.licenses="Apache-2.0"

ENV DEBIAN_FRONTEND=noninteractive \
    PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    AUTOMICE_WEIGHTS=/opt/automice/weights/model.pt

RUN apt-get update && apt-get install -y --no-install-recommends \
        libgl1 \
        libglib2.0-0 \
        ca-certificates \
        wget \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /opt/automice

COPY requirements.txt /opt/automice/requirements.txt
RUN pip install --no-cache-dir -r /opt/automice/requirements.txt

COPY automice /opt/automice/automice
COPY setup.py /opt/automice/setup.py
COPY README.md /opt/automice/README.md
RUN pip install --no-cache-dir -e /opt/automice

# Pretrained weights baked into the image (test4 checkpoint).
# scripts/build_docker.sh copies model.pt into ./weights before `docker build`.
COPY weights /opt/automice/weights

COPY scripts/docker_entrypoint.sh /opt/automice/docker_entrypoint.sh
RUN chmod +x /opt/automice/docker_entrypoint.sh

# Mount points expected by the standard SOP.
VOLUME ["/data", "/results"]

ENTRYPOINT ["/opt/automice/docker_entrypoint.sh"]
CMD ["--data", "/data", "--results", "/results"]
