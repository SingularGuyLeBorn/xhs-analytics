#!/usr/bin/env bash
# xhs-analytics adapter for cheat-on-content
# Usage: bash run.sh <note_id> <video_folder>
# Contract: https://www.xiaohongshu.com/explore/<note_id> public note detail + comments

set -euo pipefail

NOTE_ID="${1:-}"
VIDEO_FOLDER="${2:-}"

if [[ -z "$NOTE_ID" || -z "$VIDEO_FOLDER" ]]; then
    echo "Usage: bash run.sh <note_id> <video_folder>"
    exit 1
fi

# Allow override via env var; default to this repo location.
XHS_ANALYTICS_DIR="${XHS_ANALYTICS_DIR:-D:/xhs-analytics}"
PYTHON="$XHS_ANALYTICS_DIR/.venv/Scripts/python"

if [[ ! -f "$PYTHON" ]]; then
    echo "[xhs-explore adapter] Python interpreter not found: $PYTHON"
    echo "Set XHS_ANALYTICS_DIR to the root of the xhs-analytics repo."
    exit 1
fi

# Look up xsec_token from the local notes list if available.
NOTES_FILE="$XHS_ANALYTICS_DIR/data/raw/notes/my_notes.json"
XSEC_TOKEN=""
if [[ -f "$NOTES_FILE" ]]; then
    # Use Python to extract xsec_token by note_id (robust cross-platform)
    XSEC_TOKEN=$("$PYTHON" - <<PY
import json, urllib.parse, sys
note_id = "$NOTE_ID"
try:
    notes = json.load(open(r"$NOTES_FILE", encoding="utf-8"))
    for n in notes:
        if n.get("id") == note_id:
            print(urllib.parse.quote(n.get("xsecToken", ""), safe=""))
            break
except Exception as e:
    sys.exit(0)
PY
    )
fi

if [[ -z "$XSEC_TOKEN" ]]; then
    echo "[xhs-explore adapter] xsec_token not found for note $NOTE_ID in $NOTES_FILE"
    echo "Please run: xhs-analytics notes"
    exit 1
fi

echo "[xhs-explore adapter] Fetching note $NOTE_ID -> $VIDEO_FOLDER"
(
    cd "$XHS_ANALYTICS_DIR"
    "$PYTHON" -m xhs_analytics.cli adapter "$NOTE_ID" "$VIDEO_FOLDER" --xsec-token "$XSEC_TOKEN"
)
