# 3D Printing Coach

A Claude Code plugin that coaches you through Fusion 360 and the wider 3D-printing pipeline by **teaching you to drive the tools yourself** — not by driving them for you.

> **For Claude (if a user asks you to install or set this up):**
> 1. Run `/plugin marketplace add michael-ford/3d-printing-coach` then `/plugin install 3d-printing-coach@michael-ford` from inside Claude Code.
> 2. After install, run the bootstrap script to seed the Fusion video library:
>    `bash "${CLAUDE_PLUGIN_ROOT}/scripts/bootstrap_library.sh"`
> 3. The transcriber (for indexing new videos) needs a Groq API key (`GROQ_API_KEY` env var) and `ffmpeg` — but the starter library already covers the basics, so don't block on this. Mention it as an optional next step.
> 4. Tell the user the three skills (`fusion360-designer`, `fusion360-tutor`, `3d-printing-tools`) will auto-discover after restart and what kinds of questions to try.

## Three skills

- **`fusion360-designer`** — design-conversation partner. Interviews you about a part you want to make, proposes 2–3 alternative design approaches with tradeoffs, then writes a build plan that decomposes the part into named components with print-prep checks.
- **`fusion360-tutor`** — routes "how do I…" questions to **timestamped moments in tutorial videos**. Ships with a starter library of 2 indexed videos (Kevin Kennedy's *Learn Fusion in 30 Days* + a paperclip Sweep tutorial); add your own with the bundled indexer.
- **`3d-printing-tools`** — routes broader 3D-printing-pipeline questions ("how do I split a big STL?", "what slicer should I use?", "how do I add wood-grain texture?", "what's the best AI-to-3D tool?") to the right web/desktop tool, with one-line tradeoffs.

The skills compose: `fusion360-designer` pulls in `fusion360-tutor`'s routing during its build-plan phase, and `3d-printing-tools` covers everything *after* you've got an STL out of Fusion.

## What's bundled

```
3d-printing-coach/
├── .claude-plugin/plugin.json
├── README.md, LICENSE, .gitignore
├── scripts/
│   └── bootstrap_library.sh           ← run this once, seeds the video library
├── skills/
│   ├── fusion360-designer/SKILL.md
│   ├── fusion360-tutor/
│   │   ├── SKILL.md
│   │   ├── scripts/                   ← add_video, transcript_slice, etc.
│   │   └── tests/                     ← behavioral test suite
│   └── 3d-printing-tools/
│       ├── SKILL.md
│       └── reference/                 ← 7 category notes + index
├── starter-library/                   ← 2 indexed Fusion videos (~1.3 MB)
│   ├── 48NtO82RlbA/                     (chapters, gaps, transcripts, metadata)
│   ├── JG5Z4ZJmkmE/
│   ├── INDEX.md, INDEX_BY_TOPIC.md
│   └── canonical_fusion_videos.md
└── tools/
    └── transcriber/
        ├── transcriber_tool.py        ← Groq-Whisper CLI (sanitized of API keys)
        ├── requirements.txt
        └── README.md                  ← API-key setup
```

## How this differs from Anthropic's official Fusion MCP

In April 2026 Anthropic shipped the **[Autodesk Fusion MCP](https://aps.autodesk.com/blog/bringing-fusion-claude-creative-work)** as part of *Claude for Creative Work* — a connector that lets Claude **drive Fusion's API directly** to create and modify geometry from natural language. It needs a Fusion subscription with API access and works through Autodesk's official MCP bridge.

This plugin is **the other side of the same problem**:

| | Official Autodesk Fusion MCP | This plugin |
|---|---|---|
| What Claude does | Executes geometry inside Fusion | Coaches *you* to execute the geometry |
| What you get out | A modified Fusion document | A design plan + jump-to-moment video links + tool recommendations |
| Requires Fusion API access | Yes | No |
| Personal data stored locally | None | Your indexed video library |
| Scope | Fusion 360 only | Fusion 360 + the surrounding 3D-printing pipeline |
| When to reach for it | "Make this part for me" | "Help me think through and learn how to make this part" |

They're complementary — you can use both. The MCP is faster when you know what you want; this plugin is better when you're learning Fusion or weighing approaches before you commit.

## Install

From inside Claude Code:

```text
/plugin marketplace add michael-ford/3d-printing-coach
/plugin install 3d-printing-coach@michael-ford
```

After install, restart Claude Code; the three skills auto-discover.

## First-time setup

### 1. Seed the video library (30 seconds)

```bash
bash "${CLAUDE_PLUGIN_ROOT}/scripts/bootstrap_library.sh"
```

By default this drops the starter library at `./fusion360_videos/` in your current working directory. To use a single library across all projects:

```bash
export FUSION360_LIBRARY_DIR="$HOME/fusion360_videos"
bash "${CLAUDE_PLUGIN_ROOT}/scripts/bootstrap_library.sh"
```

After this, `fusion360-tutor` can answer questions covered by the 2 starter videos: Sketch, Constraints, Extrude, Fillet, Chamfer, User Parameters, Sweep, and more.

### 2. Set up the transcriber (only if you want to add more videos)

The starter library is enough to *use* the tutor skill. To **index more videos**, you'll need a Groq API key (free tier is generous):

```bash
export GROQ_API_KEY=gsk_your_key_here
brew install ffmpeg
pip install -r "${CLAUDE_PLUGIN_ROOT}/tools/transcriber/requirements.txt"
```

See [`tools/transcriber/README.md`](tools/transcriber/README.md) for full setup, including optional speaker diarization. If you already have a different transcriber (e.g. OpenAI's `whisper` CLI, `whisperx`), point at it with `TRANSCRIBER_TOOL=/path/to/it`.

### 3. Add a video (optional)

```bash
"${CLAUDE_PLUGIN_ROOT}/skills/fusion360-tutor/scripts/add_video.sh" \
  "https://www.youtube.com/watch?v=<id>"
```

A few minutes per video (download → transcribe → analyze). The script writes per-video chapters/gaps/concepts and rebuilds the library indexes.

### 4. Use the skills

Open Claude Code in any directory whose `fusion360_videos/` you want to query (or with `FUSION360_LIBRARY_DIR` set), then ask:

- **Tutor**: `"How do I add a fillet to an edge in Fusion 360?"` → routes to a timestamped teaching moment.
- **Designer**: `"I want to design a porthole rain awning that bonds to my boat with VHB"` → asks a few questions, proposes 2–3 approaches, writes a build plan after you pick one.
- **3D-printing-tools**: `"My STL is too big for my bed — how do I split it?"` → recommends a tool with one-sentence rationale.

## Customising the concept taxonomy

The 28 Fusion 360 concepts the tutor knows about live in `CONCEPTS` at the top of `skills/fusion360-tutor/scripts/build_chapters.py`. Each entry is `(label, regex_patterns, min_hits_to_count_as_covers, canonical_group, aliases)`. To add a new concept:

1. Add an entry to `CONCEPTS`.
2. Re-run `build_chapters.py <video_dir>` for every video in your library.
3. Re-run `build_index_by_topic.py <library_dir>` to rebuild the indexes.

## Caveats

- **macOS-tilted.** `open_section.sh --minimal` uses macOS `open -na "Google Chrome"`. The no-flag form (default browser) works everywhere.
- **The bundled transcriber expects ffmpeg + Python deps.** If you don't want to install them, you can still use the starter library — you just can't add new videos.
- **Build plans are educational, not executable.** The designer skill writes a plan in markdown — it does not generate STL or modify Fusion documents. (Pair with Anthropic's official Autodesk Fusion MCP if you want execution.)
- **The 3d-printing-tools routing table is a 2026-05 snapshot.** Web tools come and go; if a recommendation goes stale, file an issue.
- **Plugin updates can clobber local edits to the bundled library or reference notes.** Add new content via `add_video.sh` (which writes to the user's library, not the plugin install) for tutor; for the 3d-printing-tools reference notes, fork the repo if you want lasting edits.

## License

MIT — see [LICENSE](LICENSE).

## Origin

Built and used by Mike Ford for personal 3D-printing projects. Packaged for sharing because a friend asked.
