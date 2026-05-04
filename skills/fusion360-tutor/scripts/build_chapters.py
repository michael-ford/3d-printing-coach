#!/usr/bin/env python3
"""Build chapters.md, gaps.md, and concepts.json for one indexed video.

Reads <video_dir>/metadata.json and <video_dir>/transcript_timestamped.txt.
Writes <video_dir>/chapters.md, <video_dir>/gaps.md, <video_dir>/concepts.json.

Each concept is detected from transcript regex hits PLUS chapter-title hits
(weighted — a chapter title naming the concept is a strong signal even when
the transcript avoids the exact word). Concepts get:
  - status = covers / mentions / absent
  - teaching_moments = sorted list of interesting timestamps (chapter starts
    where the concept appears, plus the densest transcript cluster)
  - primary_moment = the best single timestamp (densest cluster, or earliest
    chapter hit if no transcript hits)

Usage: build_chapters.py <video_dir>
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path


# (label, patterns, min_hits, canonical_group, aliases)
#   canonical_group: heading in canonical_fusion_videos.md to point to when
#     this concept is absent from the library.
#   aliases: human phrasings to surface in INDEX_BY_TOPIC.md so a reader can
#     map the user's question to this concept key.
CONCEPTS: dict[str, tuple[str, list[str], int, str, list[str]]] = {
    "sketch":           ("Sketch",                       [r"\bsketch\w*"], 5, "Advanced sketching (project, intersect, splines, 3D sketches)", ["create sketch", "new sketch", "2D sketch"]),
    "constraints":      ("Sketch constraints",           [r"\bconstrain\w*", r"\bcoincident\b", r"\btangent\b", r"\bperpendicular\b", r"\bparallel\b"], 3, "Advanced sketching (project, intersect, splines, 3D sketches)", ["coincident", "tangent", "horizontal", "vertical", "equal", "fully defined sketch", "fully constrained"]),
    "parametric_dim":   ("Parametric / driven dimensions", [r"\bdriven dimension\b", r"\beditable dimension\b", r"\bchange the dimension\b"], 1, "Parametric modeling with user parameters & equations", ["driven dimension", "editable dimension", "change dimension to resize", "resizable sketch"]),
    "parametric":       ("User parameters",              [r"\buser parameter", r"\bparametric\b", r"\bchange parameters\b", r"\bmodify parameters\b"], 2, "Parametric modeling with user parameters & equations", ["user parameter", "parametric design", "equation", "formula", "variable"]),
    "extrude":          ("Extrude",                      [r"\bextrud\w*"], 3, "(covered in most beginner tutorials)", ["pull into 3D", "make 3D from sketch"]),
    "extrude_join":     ("Extrude – Join",               [r"\bextrud.{0,20}join\b", r"\bjoin operation\b", r"\bboolean join\b"], 1, "(covered in most beginner tutorials)", ["boolean union", "add to body"]),
    "extrude_cut":      ("Extrude – Cut",                [r"\bextrud.{0,20}cut\b", r"\bcut operation\b", r"\bboolean cut\b", r"\bsubtract\b"], 1, "(covered in most beginner tutorials)", ["boolean subtract", "subtract from body"]),
    "extrude_intersect": ("Extrude – Intersect",         [r"\bintersect operation\b", r"\bboolean intersect\b"], 1, "(covered in most beginner tutorials)", ["boolean intersect"]),
    "extrude_symmetric": ("Extrude – Symmetric / Two-Sides", [r"\bsymmetric\b", r"\btwo sides?\b"], 1, "(covered in most beginner tutorials)", ["both directions", "mid-plane extrude"]),
    "extrude_taper":    ("Extrude – Taper angle / Draft", [r"\btaper angle\b", r"\bdraft angle\b"], 1, "(covered in most beginner tutorials)", ["angled extrude", "draft on extrude"]),
    "revolve":          ("Revolve",                      [r"\brevolv\w*"], 2, "Revolve / Sweep / Loft (surface-of-revolution & path-based features)", ["rotate profile around axis", "lathe-style part"]),
    "sweep":            ("Sweep",                        [r"\bsweep\w*"], 2, "Revolve / Sweep / Loft (surface-of-revolution & path-based features)", ["follow a path", "profile along path"]),
    "loft":             ("Loft",                         [r"\bloft\w*"], 2, "Revolve / Sweep / Loft (surface-of-revolution & path-based features)", ["between profiles", "blend between sketches"]),
    "fillet":           ("Fillet",                       [r"\bfillet\w*"], 2, "(covered in most beginner tutorials)", ["round an edge", "rounded corner"]),
    "chamfer":          ("Chamfer",                      [r"\bchamfer\w*"], 2, "(covered in most beginner tutorials)", ["bevel an edge", "45 degree edge"]),
    "shell":            ("Shell",                        [r"\bshell\b"], 2, "Shell / Thin-wall parts", ["hollow out", "thin-wall", "wall thickness"]),
    "pattern":          ("Pattern / mirror",             [r"\bpattern\b", r"\bmirror\b"], 2, "Pattern / Mirror (rectangular, circular, on-path, mirror)", ["array", "duplicate around axis", "linear pattern", "circular pattern"]),
    "hole":             ("Hole feature",                 [r"\bhole feature\b", r"\bhole tool\b", r"\bcounterbore\b", r"\bcountersink\b"], 2, "Hole feature & Threads", ["drilled hole", "bolt hole"]),
    "thread":           ("Thread",                       [r"\bthread\w*"], 2, "Hole feature & Threads", ["threaded hole", "screw thread"]),
    "joint":            ("Joint / assembly",             [r"\bjoint\b", r"\bassembly\b", r"\brigid group\b", r"\bmotion link\b"], 2, "Joints / Assemblies (as-built, rigid, revolute, slider)", ["assemble parts", "make parts move", "revolute joint", "slider joint", "as-built"]),
    "stl":              ("STL export",                   [r"\bstl\b", r"export.*(stl|mesh)"], 2, "3D printing workflow (orientation, supports, clearances, STL settings)", ["save as stl", "export for printing", "mesh export"]),
    "timeline":         ("Timeline",                     [r"\btimeline\b"], 2, "(covered in most beginner tutorials)", ["history", "undo feature history", "edit feature"]),
    "move_copy":        ("Move / Copy",                  [r"\bmove.?/?.?copy\b", r"\bmove and copy\b"], 1, "(covered in most beginner tutorials)", ["translate body", "reposition body"]),
    "calipers":         ("Calipers / measure",           [r"\bcaliper\w*", r"\bmeasure\b"], 2, "(covered in most beginner tutorials)", ["measure part", "digital calipers"]),
    "viewport":         ("Viewport navigation",          [r"\bviewport\b", r"\borbit\b", r"\bpan\b", r"\bzoom\b"], 3, "(covered in most beginner tutorials)", ["rotate view", "navigate 3D view"]),
    "components":       ("Components / browser tree",    [r"\bcomponent\b", r"\bbrowser tree\b", r"\bobject tree\b"], 3, "Joints / Assemblies (as-built, rigid, revolute, slider)", ["new component", "body vs component"]),
    "sheet_metal":      ("Sheet metal",                  [r"\bsheet metal\b", r"\bflange\b", r"\bunfold\b"], 2, "Sheet metal", ["bend allowance", "sheet-metal flange"]),
    "save":             ("Save system / projects",       [r"\bdata panel\b", r"\bsave system\b", r"\bnew project\b"], 2, "(covered in most beginner tutorials)", ["projects vs designs", "file management"]),
}


CHAPTER_TITLE_WEIGHT = 3

TS_LINE = re.compile(r"^\[(\d+):(\d{2})(?::(\d{2}))?\]\s?(.*)$")


def fmt(sec: int) -> str:
    sec = int(sec)
    h, rem = divmod(sec, 3600)
    m, s = divmod(rem, 60)
    return f"{h}:{m:02d}:{s:02d}" if h else f"{m}:{s:02d}"


def parse_transcript(path: Path) -> list[tuple[int, str]]:
    out: list[tuple[int, str]] = []
    for raw in path.read_text().splitlines():
        m = TS_LINE.match(raw)
        if not m:
            continue
        a, b, c, text = m.groups()
        secs = (int(a) * 3600 + int(b) * 60 + int(c)) if c else (int(a) * 60 + int(b))
        out.append((secs, text.lower()))
    return out


def find_hits(lines: list[tuple[int, str]], patterns: list[str]) -> list[int]:
    regex = re.compile("|".join(patterns), re.IGNORECASE)
    return [sec for sec, text in lines if regex.search(text)]


def densest_window_start(hits: list[int], window: int = 60) -> int:
    if not hits:
        return 0
    best_count = 0
    best_start = hits[0]
    for i, t in enumerate(hits):
        count = sum(1 for h in hits[i:] if h - t <= window)
        if count > best_count:
            best_count = count
            best_start = t
    return best_start


def extract_concepts(
    lines: list[tuple[int, str]],
    chapters: list[dict],
) -> dict[str, dict]:
    result: dict[str, dict] = {}
    for key, (label, patterns, min_hits, group, aliases) in CONCEPTS.items():
        transcript_hits = find_hits(lines, patterns)
        regex = re.compile("|".join(patterns), re.IGNORECASE)
        chapter_hit_starts: list[int] = [
            int(ch["start_time"]) for ch in chapters if regex.search(ch["title"])
        ]
        weighted_hits = sorted(
            transcript_hits + chapter_hit_starts * CHAPTER_TITLE_WEIGHT
        )
        # Teaching moments surface two orthogonal signals: each chapter title
        # naming the concept, AND the densest transcript-only cluster. The
        # latter catches cases where the teacher demonstrates the concept in
        # a chapter whose title doesn't name it — e.g. Fillet is taught inside
        # "Complete Example Project (cont.)" at ~10:22.
        teaching_moments: set[int] = set(chapter_hit_starts)
        if transcript_hits:
            teaching_moments.add(densest_window_start(transcript_hits))
        teaching_moments_sorted = sorted(teaching_moments)
        if not weighted_hits:
            status = "absent"
            primary = None
        elif len(weighted_hits) >= min_hits:
            status = "covers"
            primary = densest_window_start(weighted_hits)
        else:
            status = "mentions"
            primary = weighted_hits[0]
        result[key] = {
            "label": label,
            "status": status,
            "canonical_group": group,
            "aliases": aliases,
            "hit_count": len(weighted_hits),
            "transcript_hits": len(transcript_hits),
            "chapter_title_hits": len(chapter_hit_starts),
            "primary_moment": primary,
            "teaching_moments": teaching_moments_sorted,
            "all_hits": weighted_hits,
        }
    return result


def concepts_in_span(concepts: dict[str, dict], start: int, end: int) -> list[str]:
    out = []
    for key, c in concepts.items():
        if any(start <= h < end for h in c["all_hits"]):
            out.append(key)
    return out


def build(video_dir: Path) -> None:
    meta = json.loads((video_dir / "metadata.json").read_text())
    vid = meta["id"]
    title = meta.get("title", "Unknown")
    uploader = meta.get("uploader", "Unknown")
    duration = meta.get("duration", 0)
    chapters = meta.get("chapters") or []
    url = f"https://www.youtube.com/watch?v={vid}"

    transcript_path = video_dir / "transcript_timestamped.txt"
    lines = parse_transcript(transcript_path) if transcript_path.exists() else []
    concepts = extract_concepts(lines, chapters)

    serialisable_concepts = {
        k: {kk: vv for kk, vv in c.items() if kk != "all_hits"}
        for k, c in concepts.items()
    }
    (video_dir / "concepts.json").write_text(
        json.dumps(
            {
                "video_id": vid,
                "title": title,
                "uploader": uploader,
                "url": url,
                "duration": duration,
                "concepts": serialisable_concepts,
            },
            indent=2,
        )
        + "\n"
    )

    def moments_line(c: dict) -> str:
        parts = [f"[{fmt(t)}]({url}&t={t}s)" for t in c["teaching_moments"]]
        return ", ".join(parts)

    md = [
        f"# {title}",
        "",
        f"- **Channel:** {uploader}",
        f"- **Duration:** {fmt(duration)}",
        f"- **Video ID:** `{vid}`",
        f"- **URL:** {url}",
        "",
    ]

    covered = [(k, c) for k, c in concepts.items() if c["status"] == "covers"]
    mentioned = [(k, c) for k, c in concepts.items() if c["status"] == "mentions"]

    if covered:
        md += ["## Concepts covered", ""]
        for _, c in covered:
            md.append(
                f"- **{c['label']}** — teaching moments: {moments_line(c)} "
                f"(primary: [{fmt(c['primary_moment'])}]({url}&t={c['primary_moment']}s), "
                f"{c['hit_count']} weighted hits)"
            )
        md.append("")

    if mentioned:
        md += [
            "## Concepts mentioned (light coverage — may not be a full lesson)",
            "",
        ]
        for _, c in mentioned:
            md.append(
                f"- **{c['label']}** — {moments_line(c) or f'first mentioned at [{fmt(c['primary_moment'])}]({url}&t={c['primary_moment']}s)'} "
                f"({c['hit_count']} weighted hit{'s' if c['hit_count'] != 1 else ''})"
            )
        md.append("")

    md += ["## Chapters", ""]
    for i, ch in enumerate(chapters):
        start = int(ch["start_time"])
        end = int(ch.get("end_time") or (chapters[i + 1]["start_time"] if i + 1 < len(chapters) else duration))
        enrich = concepts_in_span(concepts, start, end)
        suffix = f" *[{', '.join(enrich)}]*" if enrich else ""
        md.append(f"- [{fmt(start)} – {ch['title']}]({url}&t={start}s){suffix}")

    (video_dir / "chapters.md").write_text("\n".join(md) + "\n")

    absent = [c for c in concepts.values() if c["status"] == "absent"]
    gaps_md = [
        f"# Gaps for {vid}",
        "",
        f"Concepts from the tutor's standard Fusion 360 taxonomy that are **not** taught in *{title}*:",
        "",
    ]
    if absent:
        for c in absent:
            gaps_md.append(f"- {c['label']} → `canonical_fusion_videos.md` § *{c['canonical_group']}*")
    else:
        gaps_md.append("_None — this video covers every concept in the taxonomy._")
    gaps_md += [
        "",
        "When a user asks about one of these, don't cite this video — use `INDEX_BY_TOPIC.md` to find another, or suggest indexing a canonical video.",
    ]
    (video_dir / "gaps.md").write_text("\n".join(gaps_md) + "\n")


def main() -> None:
    if len(sys.argv) != 2:
        print("Usage: build_chapters.py <video_dir>", file=sys.stderr)
        sys.exit(1)
    build(Path(sys.argv[1]))


if __name__ == "__main__":
    main()
