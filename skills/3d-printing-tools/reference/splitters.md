---
project: 3D Printing
updated: 2026-05-01
tags: [research, 3d-printing, tools, splitter]
---

# Print Splitters

For splitting an STL too big for your build plate into printable chunks with alignment features.

## 1. Action BOX STL Splitter — primary pick

**URL:** https://split.actionbox.ca/

Free, browser-based, runs locally. Most polished of the four.

**Features:**
- Auto-add alignment pins (male/female connectors)
- 44+ printer-bed presets
- Supports STL, 3MF, OBJ
- No upload — runs in-browser

**When to use:** default for anything that won't fit on a 256 mm bed.

## 2. STL Splitter

**URL:** https://www.stl-splitter.com/

Browser-based, no upload. Generates interlocking joints with male/female peg connectors at each cut.

**When to use:** you want a simpler UI than Action BOX or just need a quick cut.

## 3. PlainMesh 3D Model Splitter

**URL:** https://www.plainmesh.com/tools/3d-model-splitter

Online, supports STL/OBJ/3MF. Adds alignment tabs.

**When to use:** alternative when others struggle with your file.

## 4. Split3r

**URL:** https://www.split3r.com/

Auto-split for standard printer sizes.

**When to use:** automated split based on your printer's bed — least configuration.

## How they relate

All four do roughly the same thing — slice + add alignment + export. **Action BOX is the safe default.** If a model fails or the connectors don't suit your assembly method, try one of the others.

**Sanity-check first:** can you reorient the model diagonally to fit? Many "needs splitting" cases are solved by rotating the part 45° and slicing across the bed diagonal in your slicer instead.
