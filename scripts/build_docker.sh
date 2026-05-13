#!/usr/bin/env bash
# Build the AutoMICE Docker image and bake the test4 checkpoint into it.
#
# Usage:
#   ./scripts/build_docker.sh                        # tag = automice:latest
#   ./scripts/build_docker.sh v1.0.0                 # also tags automice:v1.0.0
#   MODEL_SRC=/path/to/model.pt ./scripts/build_docker.sh
#   IMAGE_NAME=foo/bar ./scripts/build_docker.sh     # custom image name
#
# The script expects the test4 weights at one of:
#   * $MODEL_SRC (env var)
#   * ../../pretrained_models/test4/model.pt  (relative to repo root)
#   * ./weights/model.pt
set -euo pipefail

cd "$(dirname "$0")/.."

IMAGE_NAME="${IMAGE_NAME:-automice}"
TAG="${1:-latest}"
IMAGE="${IMAGE_NAME}:${TAG}"

DEFAULT_SRC_1="../../pretrained_models/test4/model.pt"
DEFAULT_SRC_2="./weights/model.pt"

if [[ -n "${MODEL_SRC:-}" ]]; then
    SRC="${MODEL_SRC}"
elif [[ -f "${DEFAULT_SRC_1}" ]]; then
    SRC="${DEFAULT_SRC_1}"
elif [[ -f "${DEFAULT_SRC_2}" ]]; then
    SRC="${DEFAULT_SRC_2}"
else
    echo "[build_docker] ERROR: test4 model.pt not found." 1>&2
    echo "Set MODEL_SRC=<path> or place the file at ${DEFAULT_SRC_1}." 1>&2
    exit 1
fi

mkdir -p weights
if [[ "$(readlink -f "${SRC}")" != "$(readlink -f weights/model.pt 2>/dev/null || echo)" ]]; then
    echo "[build_docker] Copying weights: ${SRC} -> weights/model.pt"
    cp -f "${SRC}" weights/model.pt
fi

echo "[build_docker] Building ${IMAGE}"
docker build -t "${IMAGE}" .

if [[ "${TAG}" != "latest" ]]; then
    docker tag "${IMAGE}" "${IMAGE_NAME}:latest"
fi

echo "[build_docker] Done. Image: ${IMAGE}"
echo "[build_docker] Next: ./scripts/save_docker_image.sh   (export to tar.gz)"
echo "[build_docker]       ./scripts/upload_release_to_hf.sh (upload to Hugging Face)"
