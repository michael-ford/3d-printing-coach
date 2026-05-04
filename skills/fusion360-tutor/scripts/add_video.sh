#!/bin/bash
set -euo pipefail

URL="${1:-}"
if [ -z "$URL" ]; then
  echo "Usage: $0 <youtube_url>" >&2
  echo "" >&2
  echo "Indexes a Fusion 360 tutorial into your library at" >&2
  echo "  \${FUSION360_LIBRARY_DIR:-\$PWD/fusion360_videos}" >&2
  exit 1
fi

SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"
PLUGIN_ROOT="$( cd "$SCRIPT_DIR/../../.." && pwd )"
TRANSCRIBER="${TRANSCRIBER_TOOL:-$PLUGIN_ROOT/tools/transcriber/transcriber_tool.py}"
LIBRARY_DIR="${FUSION360_LIBRARY_DIR:-$PWD/fusion360_videos}"
mkdir -p "$LIBRARY_DIR"

if [ ! -f "$TRANSCRIBER" ]; then
  echo "❌ Transcriber not found at $TRANSCRIBER" >&2
  echo "   Set TRANSCRIBER_TOOL=/path/to/your/transcriber.py to override." >&2
  exit 1
fi

# Seed canonical_fusion_videos.md if the library is brand-new — gives the user
# a place to record curated URLs for concepts that aren't yet indexed.
CANON="$LIBRARY_DIR/canonical_fusion_videos.md"
if [ ! -f "$CANON" ]; then
  cat > "$CANON" <<'CANON_EOF'
# Canonical Fusion 360 videos to index when gaps show up

When `INDEX_BY_TOPIC.md` puts a concept in **Not yet indexed**, the tutor uses this file to propose which video to index next. Run:

```bash
"${CLAUDE_PLUGIN_ROOT}/skills/fusion360-tutor/scripts/add_video.sh" "<youtube_url>"
```

## How to populate

For each concept group below, paste the YouTube URL of a video you've watched and want indexed. Don't let Claude guess URLs — every entry should come from a human decision. Leave blank until a real candidate shows up.

## Concept → candidate videos

### Revolve / Sweep / Loft (surface-of-revolution & path-based features)
- _TODO: add a URL_

### Shell / Thin-wall parts
- _TODO: add a URL_

### Pattern / Mirror (rectangular, circular, on-path, mirror)
- _TODO: add a URL_

### Hole feature & Threads
- _TODO: add a URL_

### Joints / Assemblies (as-built, rigid, revolute, slider)
- _TODO: add a URL_

### Parametric modeling with user parameters & equations
- _TODO: add a URL_

### Advanced sketching (project, intersect, splines, 3D sketches)
- _TODO: add a URL_

### Sheet metal
- _TODO: add a URL_

### 3D printing workflow (orientation, supports, clearances, STL settings)
- _TODO: add a URL_
CANON_EOF
  echo ">> Seeded $CANON"
fi

# Prefer uv-installed yt-dlp (kept current via `uv tool upgrade yt-dlp`) over
# the Homebrew copy, which has gone stale before and broken on YouTube's SABR
# streaming format. Override with YTDLP=/path/to/yt-dlp if needed.
YTDLP="${YTDLP:-}"
if [ -z "$YTDLP" ]; then
  if [ -x "$HOME/.local/bin/yt-dlp" ]; then
    YTDLP="$HOME/.local/bin/yt-dlp"
  else
    YTDLP="yt-dlp"
  fi
fi

echo ">> Using yt-dlp: $YTDLP ($("$YTDLP" --version 2>/dev/null || echo unknown))"
echo ">> Library:      $LIBRARY_DIR"

echo ">> Fetching metadata"
META=$("$YTDLP" -J --skip-download "$URL")
VIDEO_ID=$(echo "$META" | python3 -c "import json,sys; print(json.load(sys.stdin)['id'])")
DEST="$LIBRARY_DIR/$VIDEO_ID"
mkdir -p "$DEST"
echo "$META" > "$DEST/metadata.json"

echo ">> Downloading audio for $VIDEO_ID"
TMPMP3="/tmp/fusion360_${VIDEO_ID}.mp3"
"$YTDLP" -f "bestaudio" --extract-audio --audio-format mp3 \
  -o "/tmp/fusion360_${VIDEO_ID}.%(ext)s" "$URL"

echo ">> Transcribing (this takes a few minutes)"
python3 "$TRANSCRIBER" --file "$TMPMP3" --timestamps \
  --output "$DEST/transcript.txt" --no-review

echo ">> Extracting concepts + enriched chapters + gaps"
python3 "$SCRIPT_DIR/build_chapters.py" "$DEST"

echo ">> Rebuilding library-wide INDEX.md + INDEX_BY_TOPIC.md"
python3 "$SCRIPT_DIR/build_index_by_topic.py" "$LIBRARY_DIR"

rm -f "$TMPMP3"

echo
echo "Done. Video indexed at: $DEST"
