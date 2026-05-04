#!/bin/bash
# Seed a fusion360-tutor library with the plugin's starter videos.
#
# Usage:
#   bootstrap_library.sh [target_dir]
#
# Target resolution:
#   1. First positional argument
#   2. $FUSION360_LIBRARY_DIR
#   3. $PWD/fusion360_videos
#
# Refuses to overwrite if target already has video subdirectories — pass
# --force to merge anyway.
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PLUGIN_ROOT="$(cd "$SCRIPT_DIR/.." && pwd)"
STARTER="$PLUGIN_ROOT/starter-library"

if [ ! -d "$STARTER" ]; then
  echo "❌ Starter library not found at $STARTER" >&2
  echo "   Are you running this from inside the plugin install?" >&2
  exit 1
fi

FORCE=0
TARGET=""
for arg in "$@"; do
  case "$arg" in
    --force) FORCE=1 ;;
    -h|--help)
      sed -n '2,12p' "$0" | sed 's/^# //'
      exit 0 ;;
    *) TARGET="$arg" ;;
  esac
done

TARGET="${TARGET:-${FUSION360_LIBRARY_DIR:-$PWD/fusion360_videos}}"
mkdir -p "$TARGET"

# Detect existing videos (dirs named like youtube IDs, alphanumeric/underscore/hyphen, length 11).
EXISTING=$(find "$TARGET" -mindepth 1 -maxdepth 1 -type d -name '???????????' 2>/dev/null | wc -l | tr -d ' ')
if [ "$EXISTING" -gt 0 ] && [ "$FORCE" -ne 1 ]; then
  echo "❌ $TARGET already has $EXISTING indexed video(s)." >&2
  echo "   Pass --force to merge starter content alongside existing videos." >&2
  exit 1
fi

echo ">> Copying starter library → $TARGET"
cp -R "$STARTER"/* "$TARGET"/

echo ">> Rebuilding library indexes"
python3 "$PLUGIN_ROOT/skills/fusion360-tutor/scripts/build_index_by_topic.py" "$TARGET"

echo
echo "Done. Library seeded with:"
find "$TARGET" -mindepth 1 -maxdepth 1 -type d -name '???????????' -exec basename {} \; | sed 's/^/  - /'
echo
echo "Next: ask Claude a Fusion 360 'how do I…' question, or add your own video with:"
echo "  $PLUGIN_ROOT/skills/fusion360-tutor/scripts/add_video.sh '<youtube_url>'"
