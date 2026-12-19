#!/usr/bin/env bash
# new_project.sh <slug>  ->  ~/shorts/<slug> with the engine, tools and a demo story.py ready to edit.
set -e
KIT="$(cd "$(dirname "$0")" && pwd)"; DEST="${HOME}/shorts/${1:?usage: new_project.sh <slug>}"
mkdir -p "$DEST/work" "$DEST/frames" "$DEST/stills" "$DEST/out"
cp "$KIT"/{engine2d,timing,audio,mix,render,sheet,finish}.py "$DEST/"
[ -f "$DEST/story.py" ] || cp "$KIT/examples/story_demo.py" "$DEST/story.py"
python3 -c "import PIL, numpy" 2>/dev/null || pip install pillow numpy --break-system-packages
command -v ffmpeg >/dev/null || echo "WARNING: ffmpeg not found"
echo "project ready: $DEST"
