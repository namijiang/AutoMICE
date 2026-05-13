#!/usr/bin/env bash
# Upload an AutoMICE release to Hugging Face.
#
# Uploads (in this order, skipping anything that does not exist locally):
#   1. weights/model.pt                      -> model.pt
#   2. release/automice-image.tar.gz         -> automice-image.tar.gz
#
# Requires:
#   pip install -U "huggingface_hub[cli]"
#   hf auth login                            # one-time, with WRITE token
#
# Usage:
#   ./scripts/upload_release_to_hf.sh
#   HF_REPO=namijiang98/AutoMICE ./scripts/upload_release_to_hf.sh
set -euo pipefail

cd "$(dirname "$0")/.."

HF_REPO="${HF_REPO:-namijiang98/AutoMICE}"

WEIGHTS_PATH="weights/model.pt"
IMAGE_PATH="release/automice-image.tar.gz"

if ! command -v hf >/dev/null 2>&1 && ! command -v huggingface-cli >/dev/null 2>&1; then
    echo "[upload_release_to_hf] ERROR: neither 'hf' nor 'huggingface-cli' is on PATH." 1>&2
    echo "                       Install with: pip install -U 'huggingface_hub[cli]'" 1>&2
    exit 1
fi

CLI="hf"
SUBCMD=(upload)
if ! command -v hf >/dev/null 2>&1; then
    CLI="huggingface-cli"
fi

upload_one() {
    local local_path="$1"
    local remote_name="$2"
    if [[ ! -f "${local_path}" ]]; then
        echo "[upload_release_to_hf] SKIP (not found): ${local_path}"
        return 0
    fi
    echo "[upload_release_to_hf] Uploading ${local_path} -> ${HF_REPO}/${remote_name}"
    "${CLI}" upload "${HF_REPO}" "${local_path}" "${remote_name}" --repo-type model
}

upload_one "${WEIGHTS_PATH}" "model.pt"
upload_one "${IMAGE_PATH}"   "automice-image.tar.gz"

echo "[upload_release_to_hf] Done. Browse: https://huggingface.co/${HF_REPO}/tree/main"
