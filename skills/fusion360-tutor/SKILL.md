---
name: fusion360-tutor
description: Routing rules + indexed-video library for Autodesk Fusion 360 tool-level questions (sketching, constraints, extrudes, revolves, sweeps, fillets, chamfers, shells, patterns, joints, parameters, STL export, etc.). Use when the user asks how to use a specific Fusion 360 tool or operation. Produces timestamped jump-to-the-moment video links via the user's local library at `$PWD/fusion360_videos/` (override with `FUSION360_LIBRARY_DIR`). Also loaded by fusion360-designer during Phase B, which follows the routing rules here to attach links to its build plan — no separate invocation needed beyond loading this skill into context. Do NOT use directly when the user is describing a physical object they want to design ("I want to make…", "how would I build…") — that's fusion360-designer's domain.
---

# Fusion 360 Tutor

Combine structured design thinking with citations into a local library of indexed tutorial videos.

## Library layout

The library lives at the path resolved by `${FUSION360_LIBRARY_DIR:-$PWD/fusion360_videos}` — i.e. the env var if set, otherwise `fusion360_videos/` inside the directory you launched Claude Code from. The plugin **ships a starter library** with two indexed videos at `${CLAUDE_PLUGIN_ROOT}/starter-library/` — seed it into the user's library dir on first run with `${CLAUDE_PLUGIN_ROOT}/scripts/bootstrap_library.sh`. Add more videos with `add_video.sh`.

- `INDEX_BY_TOPIC.md` — **primary router.** Concept → list of videos that teach it, split into *Covered* / *Mentioned only* / *Not yet indexed*. Read this first on every Fusion question.
- `INDEX.md` — compact directory of indexed videos (one entry per video).
- `canonical_fusion_videos.md` — curated list of videos worth indexing next when a gap is hit. The user decides URLs; don't invent them. Auto-seeded by `add_video.sh` on first run.
- `<video_id>/`
  - `metadata.json` — full yt-dlp JSON
  - `concepts.json` — machine-readable map: concept → status (`covers` / `mentions` / `absent`), transcript hits, teaching-moment timestamp
  - `chapters.md` — human-readable chapter list with enriched titles (concept tags per chapter) + "Concepts covered" and "Concepts mentioned" sections
  - `gaps.md` — concepts from the taxonomy that this video does **not** teach
  - `transcript_timestamped.txt` — per-line `[MM:SS] text`
  - `transcript.txt` — same, without timestamps

If the library doesn't exist yet, tell the user to run `${CLAUDE_PLUGIN_ROOT}/scripts/bootstrap_library.sh` to seed the starter library, then re-ask. Don't fabricate citations against an empty library.

## Workflow

When the user asks a Fusion 360 "how do I..." question, do ALL of the following in order:

### 1. Think through the design approach FIRST (before searching)

Skip this step if `fusion360-designer` is also loaded and has already completed a Phase A for the current part — its tradeoff table + chosen approach already establishes the concept mapping. In that case go straight to step 2.

Otherwise, reason aloud through which Fusion 360 concepts are involved. Include only relevant bullets — not every question touches every concept:

- **Sketch plane** — XY / YZ / XZ, a face, or an offset/construction plane?
- **Sketch geometry** — lines, circles, arcs, splines, polygon, construction lines, project/include
- **Constraints & dimensions** — coincident, tangent, horizontal/vertical, equal, parallel, perpendicular, symmetry; parametric dimensions
- **3D feature** — extrude, revolve, sweep, loft, rib, hole, thread; new body vs join/cut/intersect
- **Modification** — fillet, chamfer, shell, draft, pattern, combine, split body
- **Multi-body / components** — component vs body, joints (as-built / motion), rigid groups
- **Parameters** — user parameters + equations
- **Export for 3D printing** — STL resolution, orientation, wall thickness/clearances

Keep this to 3–6 concise bullets.

### 2. Route through the library

1. Read `INDEX_BY_TOPIC.md` from the library directory.
2. Pick the concept(s) from step 1 that the question is really about.
3. Decide the path:
   - Concept is under **Covered** → use those video+timestamp links. These are the real teaching moments. Safe to cite confidently.
   - Concept is under **Mentioned only** → cite with hedging ("this video mentions X but doesn't fully teach it"). Offer to index a better video.
   - Concept is under **Not yet indexed** → use the **library-gap template** (below). Do not over-promise.
4. `INDEX_BY_TOPIC.md` lists **all** teaching moments per concept+video plus a *primary* (densest cluster). When the same video teaches the concept in more than one chapter, cite both — the earliest is usually the introduction, the primary is usually the applied demo.
5. For *Covered* hits where you need a precise sentence, read `chapters.md` to find the chapter containing the teaching moment, then use `scripts/transcript_slice.sh VIDEO_ID START END` to pull the exact lines (prefer this over hand-rolling a regex on `transcript_timestamped.txt`).

Don't grep every transcript on every query — `INDEX_BY_TOPIC.md` should answer routing in one read. If the library has only one indexed video, skip the `INDEX_BY_TOPIC.md` step and go straight to that video's `chapters.md`.

### 3. Present results

Reply with two sections:

1. **Design approach** — the bullet list from step 1.
2. **Watch these sections** — one bullet per span:
   - `[MM:SS – short topic](https://www.youtube.com/watch?v=VIDEO_ID&t=NNNs)` — one-sentence summary.
   - If the concept is *Mentioned only*, tag the link with `(light coverage)`.

Always include `&t=NNNs` so the link opens at the exact moment.

### 4. Optionally auto-open a section

If the user says "open", "show me", "play", or there's a single clearly dominant section:

```bash
"${CLAUDE_PLUGIN_ROOT}/skills/fusion360-tutor/scripts/open_section.sh" VIDEO_ID TIMESTAMP_SECONDS [--minimal]
```

- No flag → default browser.
- `--minimal` → Chrome app-mode window (no tabs/URL bar), autoplay at the timestamp. **macOS only.**

Open one section at a time.

### Library-gap template

When the concept falls under *Not yet indexed*, respond with the *Design approach* section, then instead of a "Watch these sections" list, produce exactly this block:

```
## Library gap

The indexed library doesn't cover **<concept>** yet. I don't want to cite a
video I haven't actually seen teach this.

Candidate videos to index (from `canonical_fusion_videos.md` under
**<concept group>**):
- <list any URLs present in that file; if none, say "none populated yet">

To add one, run:
    "${CLAUDE_PLUGIN_ROOT}/skills/fusion360-tutor/scripts/add_video.sh" "<youtube_url>"

After indexing, re-ask and I'll route into it.

If you want an immediate answer without indexing, the Autodesk help page
(https://help.autodesk.com/view/fusion360/ENU/) is the authoritative text
fallback — I can summarize it for you but I won't cite video timestamps
for it.
```

## Adding a new video to the library

```bash
"${CLAUDE_PLUGIN_ROOT}/skills/fusion360-tutor/scripts/add_video.sh" "<youtube_url>"
```

Pipeline: metadata + audio download → transcribe with timestamps → extract concepts → write `chapters.md` + `gaps.md` + `concepts.json` → rebuild `INDEX.md` + `INDEX_BY_TOPIC.md` for the whole library.

**Dependencies:** `yt-dlp` (auto-detected at `~/.local/bin/yt-dlp` or system PATH), `python3`, and a transcriber tool. The script defaults to the Groq Whisper transcriber at `~/tools/transcriber/Transcriber/transcriber_tool.py` — override with `TRANSCRIBER_TOOL=/path/to/your/transcriber.py`. Any transcriber that accepts `--file <mp3> --timestamps --output <txt> --no-review` and writes `[MM:SS] text` lines will work. See README for setup pointers.

## Helper: transcript_slice.sh

```bash
"${CLAUDE_PLUGIN_ROOT}/skills/fusion360-tutor/scripts/transcript_slice.sh" VIDEO_ID START END
# e.g. 9:04 10:00  or  0:09:04 0:10:00
```

Prints transcript lines with timestamps inside `[START, END]`. Use this instead of hand-rolling a regex when pinning a precise sentence.

## Gotchas

- **Library path is per-working-directory.** If the user runs Claude from a different project, they'll see a different (or empty) library. Set `FUSION360_LIBRARY_DIR` to share one library across projects.
- The concept taxonomy is defined in `scripts/build_chapters.py`. Adding a new concept key requires rerunning `build_chapters.py` on every video to refresh `concepts.json`, then `build_index_by_topic.py` to refresh the library indexes.
- The default transcriber path (`~/tools/transcriber/...`) reflects the original author's setup. The plugin doesn't ship a transcriber; document this in onboarding.
- `open_section.sh --minimal` uses macOS `open -na "Google Chrome"`. On Linux/Windows it'll fail; use the no-flag form (default browser) instead.
