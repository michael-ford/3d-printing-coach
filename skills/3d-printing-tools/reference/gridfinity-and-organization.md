---
project: 3D Printing
updated: 2026-05-01
tags: [research, 3d-printing, gridfinity, tool-organization]
---

# Gridfinity & Tool-Organization Tools

For workshop organization via 3D printing — bins, baseplates, and tool-shape inserts.

## 1. gridfinitygenerator.com

**URL:** https://gridfinitygenerator.com/en
**Creator:** Marcus Svensson (passion project)

Free, web-based parametric Gridfinity generator. Three model types:

- **Box** — customizable bins (dimensions, walls)
- **Baseplate** — grid foundation
- **Cutout** — import an existing STL and generate a fitted insert around it

**Workflow:** pick a model type → tweak parameters in an interactive editor → export STL.

**Pricing:** Free. Optional paid tier for additional saved-model storage.

**Verdict:** Simplest of the three. Cutout-from-STL is the differentiator — useful when you already have a 3D scan/model of the thing you want to store.

## 2. Gridfinity Rebuilt — Perplexing Labs

**URL:** https://gridfinity.perplexinglabs.com/

Most comprehensive. Built on OpenSCAD, runs as WASM in-browser with real-time 3D preview.

**Supports multiple Gridfinity variants:** Gridfinity Rebuilt, Gridfinity Extended, Rugged Box, GRIPS, GridFlock, Anylid, Multiboard, openGrid, honeycomb storage wall.

**Features:** custom-sized bins/baseplates, magnet integration, screw-together, label tabs, vase-mode bin variants, direct STL download or order printed.

**Pricing:** Free; option to order printed parts.

**Verdict:** Power-user choice. Steeper UI, but one tool for everything.

## 3. ToolTrace AI

**URL:** https://www.tooltrace.ai/

AI-vision tool for generating fitted shadowbox-foam or Gridfinity inserts **from a photograph** of your tools.

**Workflow:** lay tools on standard paper → snap photo → system auto-detects outlines → export DXF/SVG/STL or order cut/printed.

**Output modes:** shadowbox foam, or Gridfinity configuration.

**Pricing:** Free (3 active designs, basic detection) / Pro $8/mo (unlimited, advanced detection).

**Verdict:** Photo → STL is the killer feature — skips the manual CAD step. Worth a free-tier trial before committing.

## How they relate

| Tool | Best for | Manual effort |
|------|----------|---------------|
| gridfinitygenerator.com | Quick parametric bins, STL-based cutouts | Low |
| Perplexing Labs | Power user, multiple Gridfinity variants | Medium |
| ToolTrace AI | Tool-shape inserts from a photo | Lowest (AI does it) |

Reasonable workflow: **Perplexing Labs for baseplates + standard bins, ToolTrace for custom tool inserts on top of those baseplates.**
