#!/usr/bin/env bash
# End-user installer: download the AutoMICE Docker image tarball from
# Hugging Face and load it into the local Docker daemon.
#
# After this script finishes, you can run inference with:
#   docker run --gpus all --rm \
#       -v /your/inputs:/data -v /your/outputs:/results \
#       automice:latest --data /data --results /results
#
# Usage:
#   ./scripts/install_from_hf.sh                               # default repo
#   HF_REPO=namijiang98/AutoMICE ./scripts/install_from_hf.sh
#   ARCHIVE=/path/to/automice-image.tar.gz ./scripts/install_from_hf.sh   # offline
set -euo pipefail

HF_REPO="${HF_REPO:-namijiang98/AutoMICE}"
FILENAME="${FILENAME:-automice-image.tar.gz}"
DEST_DIR="${DEST_DIR:-${HOME}/.cache/automice}"
ARCHIVE="${ARCHIVE:-}"

if ! command -v docker >/dev/null 2>&1; then
    echo "[install_from_hf] ERROR: docker is not installed." 1>&2
    exit 1
fi

if [[ -z "${ARCHIVE}" ]]; then
    mkdir -p "${DEST_DIR}"
    ARCHIVE="${DEST_DIR}/${FILENAME}"
    URL="https://huggingface.co/${HF_REPO}/resolve/main/${FILENAME}"

    if [[ -f "${ARCHIVE}" ]]; then
        echo "[install_from_hf] Already cached: ${ARCHIVE}"
    else
        echo "[install_from_hf] Downloading ${URL}"
        echo "[install_from_hf]            -> ${ARCHIVE}"
        if command -v curl >/dev/null 2>&1; then
            curl -L --fail -o "${ARCHIVE}" "${URL}"
        elif command -v wget >/dev/null 2>&1; then
            wget -O "${ARCHIVE}" "${URL}"
        else
            echo "[install_from_hf] ERROR: need curl or wget on PATH." 1>&2
            exit 1
        fi
    fi
fi

echo "[install_from_hf] Loading image into Docker (this may take a minute)"
gunzip -c "${ARCHIVE}" | docker load

echo
echo "[install_from_hf] Done. Try:"
echo "  docker images | grep automice"
echo "  docker run --gpus all --rm \\"
echo "      -v /your/inputs:/data -v /your/outputs:/results \\"
echo "      automice:latest --data /data --results /results"
