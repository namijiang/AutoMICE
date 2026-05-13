#!/usr/bin/env bash
# AutoMICE container entrypoint.
#
# All arguments are forwarded to the `automice` CLI installed in the image.
# Standard mappings:
#   --data    -> /data    (input NIfTI directory)
#   --results -> /results (output segmentation directory)
set -euo pipefail

if [[ "${1:-}" == "bash" || "${1:-}" == "sh" ]]; then
    exec "$@"
fi

# Quick sanity check: warn if expected mounts are empty.
if [[ -d "/data" ]] && [[ -z "$(ls -A /data 2>/dev/null || true)" ]]; then
    echo "[automice] WARNING: /data is empty. Did you forget '-v /host/inputs:/data'?" 1>&2
fi
if [[ ! -d "/results" ]]; then
    mkdir -p /results
fi

exec automice "$@"
