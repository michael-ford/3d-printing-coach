---
project: 3D Printing
updated: 2026-05-01
tags: [research, 3d-printing, tools, mesh, texture]
---

# Mesh Texture Tools

Adding surface texture (wood grain, leather, fabric, brick, custom heightmaps) to 3D models. The principle: a grayscale image is treated as a displacement map — black = no displacement, white = max deflection.

## 1. BumpMesh — primary pick

**URL:** https://bumpmesh.com/
**Source:** https://github.com/CNCKitchen/stlTexturizer
**Creator:** Stefan Hermann (CNC Kitchen)

Free, open-source, browser-based. Runs locally — no account, no upload, no tracking. Free for commercial use.

**Inputs:** STL, OBJ, 3MF + your own grayscale heightmap (or pick from 24 built-in textures).

**Features:**
- Multiple projection modes — triplanar (default), cylindrical, spherical, planar
- Displacement height, scale, masking controls
- Per-face masking to exclude surfaces
- Beta: mesh regularization, texture baking
- Undo/redo + project save

**When to use:** post-process an existing STL to add surface character before slicing. Better than slicer-side fuzzy skin when you want a *specific* pattern (e.g. wood grain) baked into the geometry.

**Vibe-coded in ~1 week.** Source on GitHub if you want to tinker.

## 2. Slicer-side fuzzy skin

Built into **Cura, PrusaSlicer, OrcaSlicer, Bambu Studio**. Adds randomized noise to outer perimeters during slicing — no mesh modification.

**When to use:** you just want "not glossy" — hides layer lines, matte finish, no specific pattern. Faster than BumpMesh because there's no mesh export step.

**Limitation:** random noise only. Can't do wood grain, brick, or custom patterns.

## 3. Fusion-Fuzzy-Skin add-in (Fusion 360)

**URL:** https://github.com/TLTB-YT/Fusion-Fuzzy-Skin

Free Fusion 360 add-in that adds fuzzy-skin-style texture inside CAD (also vibe-coded with Claude). Same idea as BumpMesh but applied during modeling rather than as a post-process.

**When to use:** you're already in Fusion 360 and want the texture to live in the parametric tree, not get baked into a separate STL.

## How they relate

| Tool | Where it runs | Pattern flexibility | Use when |
|---|---|---|---|
| Slicer fuzzy skin | Slicer (already there) | Random noise only | "I just want it matte" |
| BumpMesh | Browser, post-CAD | Custom heightmaps + 24 presets | "I want wood grain / leather / brick" |
| Fusion-Fuzzy-Skin | Fusion 360 | Random noise (parametric) | "I'm already in Fusion and want it in the tree" |
