---
project: 3D Printing
updated: 2026-05-01
tags: [research, 3d-printing, tools, mesh, editing]
---

# Mesh Editing & Repair Tools

For sculpting, repairing, decimating, or transforming an existing STL/OBJ. Distinct from CAD (Fusion 360) — these work on polygons, not parametric features.

## 1. SculptGL — browser sculpting

**URL:** https://stephaneginier.com/sculptgl/

Free, browser-based, no install. Surprisingly powerful organic-sculpting tools.

**Brushes:** brush, inflate, smooth, twist, drag, flatten, pinch, crease, mask.

**When to use:** you want to make organic edits to an STL — soften an angle, push out a bump, sculpt an organic shape from scratch.

**Limitation:** not a precision/dimension tool. Don't use it when you need a 5.0 mm radius — use Fusion.

## 2. MeshInspector — repair & decimate

**URL:** https://meshinspector.com/feature/stl-editor/

Cross-platform (browser + desktop). Fast STL viewer + repair + decimate.

**When to use:** you have an STL with errors (non-manifold, holes, flipped normals) or it's too dense for your slicer to handle. MeshInspector fixes both.

## 3. Meshmixer — the OG (legacy but still works)

**URL:** https://meshmixer.org/

Autodesk discontinued official support, but the free desktop tool is still widely used and rock-solid for STL repair, hollowing, custom supports, and reorientation.

**When to use:** classic STL surgery — auto-repair, hollow for resin printing, place custom supports, boolean two STLs together. Many tutorials still reference it.

## 4. Blender — full-featured but heavy

**URL:** https://www.blender.org/

Free, open-source, do-anything 3D. Has mesh repair (3D Print Toolbox add-on), sculpting, retopology, modifiers.

**When to use:** the others can't do it. Steepest learning curve of the four. Worth the investment if you do this often.

## How they relate

| Tool | Browser? | Best at | Skip if |
|---|---|---|---|
| SculptGL | ✅ | Organic edits, fast no-install | You need precise dimensions |
| MeshInspector | ✅ | Repair + decimate | You need to sculpt or modify shape |
| Meshmixer | Desktop | Repair, hollowing, custom supports | You want active development |
| Blender | Desktop | Anything, especially with add-ons | You just need a quick fix |
