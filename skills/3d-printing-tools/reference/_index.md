---
project: 3D Printing
updated: 2026-05-01
tags: [research, 3d-printing, tools, index]
---

# 3D Printing Tools — Research Index

Categorized notes on free / cheap tools for the 3D printing pipeline. Each subpage = one task category with the leading tools, tradeoffs, and pricing.

## Categories

- [[tools/gridfinity-and-organization]] — Gridfinity generators, ToolTrace AI for tool inserts (workshop org)
- [[tools/mesh-texture]] — BumpMesh and similar surface-texture tools
- [[tools/mesh-editing]] — sculpt, repair, decimate STLs (SculptGL, MeshInspector, Meshmixer, Blender)
- [[tools/splitters]] — split big prints to fit your bed (Action BOX, STL Splitter, PlainMesh, Split3r)
- [[tools/calibration]] — calibration models + calculators (Benchy, Calicat, printpal.io)
- [[tools/slicers]] — OrcaSlicer, Bambu Studio, PrusaSlicer
- [[tools/scan-and-ai]] — photogrammetry scanners + AI text/image-to-3D (KIRI, Polycam, RealityScan, Meshy, Tripo, CSM)

## Sister skill

The companion skill `3d-printing-tools` (loaded for this project) routes "what should I use for X?" questions to the right category file. Lives at `~/Documents/Claude/Projects/3D Printing/.claude/skills/3d-printing-tools/`.

## Maintenance

Add new tools to the relevant category file. Add new categories by creating `tools/<name>.md` and adding a line to this index + a corresponding row to the skill's routing table.
