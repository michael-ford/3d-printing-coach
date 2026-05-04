---
project: 3D Printing
updated: 2026-05-01
tags: [research, 3d-printing, tools, scanning, ai-generation]
---

# Scan-to-Mesh & AI Generation

Two related ways to get a 3D model without doing CAD: **scan a real object** (photogrammetry) or **generate from a prompt/image** (AI).

---

## Scan-to-mesh (photogrammetry)

### KIRI Engine — primary free pick

**URL:** https://www.kiriengine.app/

Phone app (iOS/Android) + web. Photogrammetry + Neural Radiance Fields (NeRF→mesh).

**Free tier exports:** FBX, OBJ, **STL** — i.e. usable for 3D printing without paying.

**When to use:** scan a physical object you want to print or remix. Best free-tier-to-STL pipeline.

### Polycam

**URL:** https://poly.cam/

Phone app + web. Supports photogrammetry, 3D Gaussian Splatting, **and LiDAR** (iPhone Pro/Pro Max).

**Free tier limitation:** export restricted to glTF — no STL without paid plan. Files must be "published" to be exportable.

**When to use:** you have an iPhone with LiDAR and want fast room/large-object scans, *and* you'll pay for export. Free tier is more demo than workflow.

### RealityScan (Epic Games)

**URL:** https://www.unrealengine.com/en-US/realityscan

Photogrammetry-only, free. Up to 300 photos per scan; heavier and slower processing; great on textured subjects.

**When to use:** desktop-grade results for one-off important scans, especially if you're already in the Unreal/Epic ecosystem.

---

## AI text/image-to-3D generation

### Meshy — best for 3D printing

**URL:** https://www.meshy.ai/

Text-to-3D, image-to-3D, AI texturing. **97% slicer pass rate on character/figurine models** (top of pack for print-readiness). One-click Bambu Studio integration, 3MF export, Blender/Unity/Unreal plugins.

**When to use:** you want a model you can actually slice and print without a long Meshmixer repair session. Best-in-class for figurines.

### Tripo

**URL:** https://www.tripo3d.ai/

Fastest of the major generators (~10s per model). Auto-repair feature proactively fixes non-manifold geometry and holes.

**When to use:** rapid iteration; you want clean topology fast; budget-conscious.

### CSM (Common Sense Machines)

**URL:** https://www.csm.ai/

Image-to-3D specialist. Strong at turning a single drawing/photo into a 3D mesh.

**When to use:** you have a 2D source you want to lift to 3D rather than a text description.

---

## How the categories relate

| You have... | Use |
|---|---|
| The physical object | KIRI Engine (default) → MeshInspector to clean → slice |
| A text idea | Meshy (print-readiness) or Tripo (speed) |
| A 2D image | CSM (image-first) or Meshy/Tripo image mode |
| iPhone w/ LiDAR + paid plan | Polycam |

After any AI/scan output, expect to repair the mesh — see [[mesh-editing]] (MeshInspector or Meshmixer).
