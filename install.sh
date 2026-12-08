#!/bin/sh
# One-line installer:
#   curl -fsSL https://raw.githubusercontent.com/Thulaa123/sri-lanka-pdpa-skill/main/install.sh | sh
#   curl -fsSL .../install.sh | sh -s -- --scope project --project . --hook
set -eu
REPO="${PDPA_REPO:-Thulaa123/sri-lanka-pdpa-skill}"
REF="${PDPA_REF:-main}"
PY="$(command -v python3 || command -v python)" || { echo "python3 is required" >&2; exit 1; }
TMP="$(mktemp -d)"
trap 'rm -rf "$TMP"' EXIT
curl -fsSL "https://codeload.github.com/$REPO/tar.gz/$REF" | tar -xz -C "$TMP"
"$PY" "$TMP"/*/install.py "$@"
