#!/bin/bash
set -euo pipefail

VIDEO_ID="${1:-}"
TIMESTAMP="${2:-}"
MODE="${3:-}"

if [ -z "$VIDEO_ID" ] || [ -z "$TIMESTAMP" ]; then
  echo "Usage: $0 VIDEO_ID TIMESTAMP_SECONDS [--minimal]" >&2
  exit 1
fi

URL="https://www.youtube.com/watch?v=${VIDEO_ID}&t=${TIMESTAMP}s"
EMBED_URL="https://www.youtube.com/embed/${VIDEO_ID}?start=${TIMESTAMP}&autoplay=1"

# Uploaders can block embedding (Error 153). Probe the embed endpoint; if it
# refuses, fall back to the regular watch URL so --minimal still opens something.
embed_ok=1
if command -v curl >/dev/null 2>&1; then
  body="$(curl -fsSL --max-time 5 "$EMBED_URL" 2>/dev/null || true)"
  if [ -z "$body" ] || echo "$body" | grep -qE 'Video unavailable|UNPLAYABLE|embeddingAllowed":false'; then
    embed_ok=0
  fi
fi

if [ "$MODE" = "--minimal" ]; then
  if [ "$embed_ok" = "1" ]; then
    open -na "Google Chrome" --args --app="$EMBED_URL"
  else
    # Embedding blocked — open the watch page in an app-mode window instead.
    open -na "Google Chrome" --args --app="$URL"
  fi
else
  open "$URL"
fi
