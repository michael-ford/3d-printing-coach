---
name: 3d-printing-tools
description: Routing rules for "what tool should I use for this 3D printing task?" Use when the user describes a task in the 3D-printing pipeline (split a big STL, add surface texture, repair a mesh, calibrate a printer, scan a real object, generate a model from text/image, generate Gridfinity bins, pick a slicer) and wants to know which tool to reach for. Maps intent → category → recommended tool, with the tradeoffs that determine the pick. Backed by per-category research notes bundled with this plugin at `${CLAUDE_PLUGIN_ROOT}/skills/3d-printing-tools/reference/`. Do NOT use for Fusion 360 modeling questions — those belong to `fusion360-tutor` / `fusion360-designer`.
---

# 3D Printing Tools Router

Maps a user's task intent to the right tool, citing the bundled reference note that backs the recommendation. Mirrors the fusion360-tutor pattern: short routing rules + linked deeper detail.

## Library layout

Reference notes (one per task category) live under this skill's `reference/` directory:

- `${CLAUDE_PLUGIN_ROOT}/skills/3d-printing-tools/reference/_index.md` — index
- `reference/gridfinity-and-organization.md`
- `reference/mesh-texture.md`
- `reference/mesh-editing.md`
- `reference/splitters.md`
- `reference/calibration.md`
- `reference/slicers.md`
- `reference/scan-and-ai.md`

Read the category file when you need full pricing, feature, or pros/cons detail. The routing table below is enough for picking — the file is for explaining the pick.

## Workflow

When the user describes a 3D-printing task without naming a tool, do this in order:

### 1. Classify the intent

Map the user's language to one of the categories below. If two categories overlap (e.g. "I scanned a thing and want to print it" → scan + mesh-editing + slicer), name the pipeline as a sequence of categories.

### 2. Pick the recommended tool from the routing table

The table is opinionated. Lead with the recommended pick and **one sentence on why** — pulled from the category file.

### 3. Offer the alternative when there's a meaningful tradeoff

If the second-best tool wins on a real axis (price, platform, ease, output format), name it. Don't list every tool — that's the category file's job.

### 4. Only read the category file when the user wants depth

Don't preemptively read every category file. Read it when:
- The user asks "why?" or "compare them"
- The recommended tool is in question (e.g. "I tried that, didn't like it")
- You need pricing or feature specifics to answer the next question

## Routing table

| User intent | Category | Default pick | Pick because | Reference note |
|---|---|---|---|---|
| "Add wood grain / leather / brick texture to my STL" | mesh-texture | **BumpMesh** | Browser, free, custom heightmaps + 24 presets | `reference/mesh-texture.md` |
| "Just make this look matte / hide layer lines" | mesh-texture | **Slicer fuzzy skin** (Cura/Prusa/Orca/Bambu) | Already in your slicer; no mesh export | `reference/mesh-texture.md` |
| "Repair this broken / non-manifold STL" | mesh-editing | **MeshInspector** (browser) or **Meshmixer** (desktop) | Both auto-repair; MeshInspector if you want browser-only | `reference/mesh-editing.md` |
| "Decimate / simplify this dense STL" | mesh-editing | **MeshInspector** | Fast, browser, purpose-built | `reference/mesh-editing.md` |
| "Sculpt / push / pull on this organic shape" | mesh-editing | **SculptGL** | Browser sculpt brushes; no install | `reference/mesh-editing.md` |
| "Hollow this resin print / add custom supports" | mesh-editing | **Meshmixer** | Discontinued but still the best at this | `reference/mesh-editing.md` |
| "This STL is too big for my bed — split it" | splitters | **Action BOX STL Splitter** | Polished, 44+ printer presets, alignment pins, browser | `reference/splitters.md` |
| "Help me calibrate my printer / new filament" | calibration | **OrcaSlicer's built-in calibration suite** | Most complete in 2026; works on any printer | `reference/calibration.md` + `reference/slicers.md` |
| "I need a calibration test print" | calibration | **3DBenchy** (broad) or **All-In-One Calibration Test** (focused) | Industry standard / single-print covers many axes | `reference/calibration.md` |
| "Cost / time / filament-drying calculator" | calibration | **printpal.io/tools** | Free, comprehensive, no signup | `reference/calibration.md` |
| "Which slicer should I use?" | slicers | **OrcaSlicer** (default) — but **Bambu Studio** if Bambu printer | Most powerful + best calibration suite; Bambu Studio is smoother on Bambu hardware | `reference/slicers.md` |
| "Generate Gridfinity bins / baseplates" | gridfinity-and-organization | **Gridfinity Rebuilt (Perplexing Labs)** | Most variants supported, real-time preview | `reference/gridfinity-and-organization.md` |
| "Make a tool tray / shadowbox foam from a photo of my tools" | gridfinity-and-organization | **ToolTrace AI** | Photo→STL is the killer feature; free tier exists | `reference/gridfinity-and-organization.md` |
| "Scan this real object so I can print/remix it" | scan-and-ai | **KIRI Engine** | Free tier exports STL; photogrammetry + NeRF | `reference/scan-and-ai.md` |
| "Generate a 3D model from a text prompt — and I want to print it" | scan-and-ai | **Meshy** | Highest slicer pass rate (97% on figurines); 3MF export | `reference/scan-and-ai.md` |
| "Generate a 3D model fast / cheap / iterating" | scan-and-ai | **Tripo** | ~10s per gen; auto-repair non-manifold | `reference/scan-and-ai.md` |
| "Turn this image / drawing into 3D" | scan-and-ai | **CSM** or **Meshy image mode** | Image-to-3D is CSM's specialty | `reference/scan-and-ai.md` |

## Pipelines (multi-category answers)

Common task chains the routing table doesn't cover in one row:

- **Real object → printable STL:** KIRI Engine (scan) → MeshInspector (clean / decimate) → OrcaSlicer (slice).
- **AI-generated model → printable STL:** Meshy or Tripo (generate) → MeshInspector or Meshmixer (repair if needed) → OrcaSlicer (slice + calibrate first).
- **Designed in Fusion 360 with character:** Fusion (model) → BumpMesh (texture) → OrcaSlicer (slice).
- **Workshop organization:** Perplexing Labs (baseplates + standard bins) + ToolTrace AI (custom tool inserts on top).
- **New printer or new filament:** OrcaSlicer calibration wizards → 3DBenchy → production.

## Format your answer

Two parts, in this order:

1. **Pick** — one line: tool name + URL + the one-sentence "why" from the table.
2. **Tradeoff** — one line on the alternative *if* there's a real tradeoff (skip if not).

Then offer to read the category file for depth, or answer the next question. **Don't dump the whole category file unless asked.**

Example:

> **Pick:** [BumpMesh](https://bumpmesh.com/) — free browser tool that bakes a custom grayscale heightmap into your STL. Best fit for "wood grain on this STL."
>
> **Tradeoff:** if you only want a generic matte/fuzzy look (no specific pattern), the fuzzy-skin setting in your slicer is faster — no mesh export. See `reference/mesh-texture.md` for the full comparison.

## Adding to the library

When you learn about a new tool worth keeping:

1. If it fits an existing category → append it to `${CLAUDE_PLUGIN_ROOT}/skills/3d-printing-tools/reference/<category>.md`. Update the "How they relate" table.
2. If it's a new category → create `reference/<new-category>.md`, add a row to `reference/_index.md`, and add a row (or rows) to the routing table above.
3. If routing changes (e.g. new default pick), update the routing table above first — it's what the agent reads on every query.

Note: edits made to a plugin install will be lost on plugin update. For persistent customizations, fork the repo or clone it locally and load via `/plugin marketplace add <local-path>`.

## Gotchas

- **Don't recommend a tool you haven't checked recently.** Web tools come and go. If the user reports a recommended tool is dead/changed, flag it (and recommend the user file an issue against this plugin).
- **Don't reach for this skill for Fusion 360 questions** — those go to `fusion360-tutor` (tool-level) or `fusion360-designer` (part-level).
- **Don't quote pricing from memory.** It changes. Read the category file or check the tool's site if pricing is the deciding factor.
