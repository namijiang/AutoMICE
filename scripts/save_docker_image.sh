#!/usr/bin/env bash
# Export the AutoMICE Docker image to a single gzipped tar archive that
# can be uploaded to Hugging Face (no Docker Hub required).
#
# Usage:
#   ./scripts/save_docker_image.sh                       # writes ./release/automice-image.tar.gz
#   IMAGE=automice:v1.0.0 ./scripts/save_docker_image.sh
#   OUTPUT=/tmp/foo.tar.gz ./scripts/save_docker_image.sh
set -euo pipefail

cd "$(dirname "$0")/.."

IMAGE="${IMAGE:-automice:latest}"
OUTPUT="${OUTPUT:-./release/automice-image.tar.gz}"

if ! docker image inspect "${IMAGE}" >/dev/null 2>&1; then
    echo "[save_docker_image] ERROR: image '${IMAGE}' not found locally." 1>&2
    echo "                    Build it first:  ./scripts/build_docker.sh" 1>&2
    exit 1
fi

mkdir -p "$(dirname "${OUTPUT}")"

echo "[save_docker_image] Exporting ${IMAGE} -> ${OUTPUT}"
echo "[save_docker_image] (this can take a few minutes; image is ~8.5 GB uncompressed)"

# `gzip -1` compresses ~3x faster than default and the result is only ~5%
# bigger; the bulk of the image is already-compressed wheels and weights.
docker save "${IMAGE}" | gzip -1 > "${OUTPUT}"

SIZE=$(du -h "${OUTPUT}" | awk '{print $1}')
echo "[save_docker_image] Done. Size: ${SIZE}"
echo "[save_docker_image] Next: ./scripts/upload_release_to_hf.sh"
