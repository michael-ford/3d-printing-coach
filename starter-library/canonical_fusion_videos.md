# Canonical Fusion 360 videos to index when gaps show up

When `INDEX_BY_TOPIC.md` puts a concept in **Not yet indexed**, the tutor should use this file to propose which video to index next. The user can then run:

```bash
.claude/skills/fusion360-tutor/scripts/add_video.sh "<youtube_url>"
```

## How to populate

For each concept group below, paste the YouTube URL of a video the user has watched and liked (or one the user asks Claude to evaluate). Do **not** let Claude guess URLs — every entry should come from a human decision. Leave blank until a real candidate shows up.

## Concept → candidate videos

### Revolve / Sweep / Loft (surface-of-revolution & path-based features)
- https://www.youtube.com/watch?v=JG5Z4ZJmkmE — Product Design Online (Kevin Kennedy) • *Day 3 of Learn Autodesk Fusion in 30 Days! (2026 EDITION)* — paperclip via Sweep (profile + path)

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
