#!/usr/bin/env bash
# Convenience wrapper for running AutoMICE Docker on a host folder.
#
# Usage:
#   ./scripts/run_docker.sh <host-input-dir> <host-output-dir> [extra-args...]
#
# Example:
#   ./scripts/run_docker.sh /tmp/mouse_ct /tmp/mouse_seg --device cuda
#
# The default image name is `automice:latest`. Override with IMAGE=... if you
# loaded the tarball under a different tag.
set -euo pipefail

IMAGE="${IMAGE:-automice:latest}"

if [[ "$#" -lt 2 ]]; then
    echo "Usage: $0 <host-input-dir> <host-output-dir> [extra automice args...]" 1>&2
    exit 1
fi

IN_DIR="$(readlink -f "$1")"
OUT_DIR="$(readlink -f "$2")"
shift 2

mkdir -p "${OUT_DIR}"

GPU_FLAG=""
if command -v nvidia-smi >/dev/null 2>&1; then
    GPU_FLAG="--gpus all"
fi

echo "[run_docker] image=${IMAGE}"
echo "[run_docker] inputs  ${IN_DIR}  ->  /data"
echo "[run_docker] outputs ${OUT_DIR} ->  /results"

# shellcheck disable=SC2086
docker run --rm ${GPU_FLAG} \
    -v "${IN_DIR}":/data:ro \
    -v "${OUT_DIR}":/results \
    "${IMAGE}" \
    --data /data --results /results "$@"
