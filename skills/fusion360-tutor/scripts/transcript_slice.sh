#!/bin/bash
set -euo pipefail

VIDEO_ID="${1:-}"
START="${2:-}"
END="${3:-}"

if [ -z "$VIDEO_ID" ] || [ -z "$START" ] || [ -z "$END" ]; then
  cat >&2 <<EOF
Usage: $0 VIDEO_ID START END
  START/END as MM:SS or HH:MM:SS (e.g. 9:04 or 0:09:04)

Prints transcript lines whose timestamp is inside [START, END].

Library dir resolves to \${FUSION360_LIBRARY_DIR:-\$PWD/fusion360_videos}.
EOF
  exit 1
fi

LIBRARY_DIR="${FUSION360_LIBRARY_DIR:-$PWD/fusion360_videos}"
TRANSCRIPT="$LIBRARY_DIR/$VIDEO_ID/transcript_timestamped.txt"

if [ ! -f "$TRANSCRIPT" ]; then
  echo "Transcript not found: $TRANSCRIPT" >&2
  echo "Hint: set FUSION360_LIBRARY_DIR or run from the directory whose fusion360_videos/ holds the video." >&2
  exit 1
fi

python3 - "$TRANSCRIPT" "$START" "$END" <<'PY'
import re, sys
path, start_s, end_s = sys.argv[1], sys.argv[2], sys.argv[3]

def to_sec(s: str) -> int:
    parts = [int(p) for p in s.split(":")]
    if len(parts) == 2: return parts[0] * 60 + parts[1]
    if len(parts) == 3: return parts[0] * 3600 + parts[1] * 60 + parts[2]
    raise SystemExit(f"bad timestamp: {s}")

start, end = to_sec(start_s), to_sec(end_s)
ts = re.compile(r"^\[(\d+):(\d{2})(?::(\d{2}))?\]")
with open(path) as f:
    for line in f:
        m = ts.match(line)
        if not m:
            continue
        a, b, c = m.groups()
        t = int(a) * 3600 + int(b) * 60 + int(c) if c else int(a) * 60 + int(b)
        if start <= t <= end:
            sys.stdout.write(line)
PY
