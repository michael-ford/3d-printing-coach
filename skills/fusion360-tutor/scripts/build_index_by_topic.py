#!/usr/bin/env python3
"""Aggregate per-video concepts.json files into library-wide indexes.

Reads every <library_dir>/<video_id>/concepts.json.
Writes:
  - <library_dir>/INDEX_BY_TOPIC.md — concept → videos, with ALL teaching
    moments per video (not just one), plus aliases for each concept and
    canonical-file group pointers for Not-yet-indexed concepts.
  - <library_dir>/INDEX.md — compact video directory.

Usage: build_index_by_topic.py <library_dir>
"""
from __future__ import annotations

import json
import sys
from collections import defaultdict
from pathlib import Path


def fmt(sec: int) -> str:
    sec = int(sec)
    h, rem = divmod(sec, 3600)
    m, s = divmod(rem, 60)
    return f"{h}:{m:02d}:{s:02d}" if h else f"{m}:{s:02d}"


def load_videos(library_dir: Path) -> list[dict]:
    return [
        json.loads(p.read_text()) for p in sorted(library_dir.glob("*/concepts.json"))
    ]


def concept_links(v: dict, c: dict) -> str:
    moments = c.get("teaching_moments") or [c["primary_moment"]]
    parts = [f"[{fmt(t)}]({v['url']}&t={t}s)" for t in moments if t is not None]
    primary = c.get("primary_moment")
    line = f"{v['video_id']}: {', '.join(parts)} — {v['uploader']} • *{v['title']}*"
    if primary is not None and len(parts) > 1:
        line += f" (primary {fmt(primary)})"
    return line


def build_index_by_topic(videos: list[dict]) -> str:
    covers: dict[str, list[tuple[dict, dict]]] = defaultdict(list)
    mentions: dict[str, list[tuple[dict, dict]]] = defaultdict(list)
    concept_meta: dict[str, dict] = {}

    for v in videos:
        for key, c in v["concepts"].items():
            concept_meta[key] = {
                "label": c["label"],
                "aliases": c.get("aliases") or [],
                "canonical_group": c.get("canonical_group") or "",
            }
            if c["status"] == "covers":
                covers[key].append((v, c))
            elif c["status"] == "mentions":
                mentions[key].append((v, c))

    lines = [
        "# Fusion 360 Concepts → Videos",
        "",
        "Library-wide topic router. When the user asks about a Fusion 360 concept, look it up here first. The *Also phrased as* lists help map user phrasing to a concept key.",
        "",
        "## Covered",
        "",
        "Concepts the video actually teaches. Each line shows **all** teaching moments in that video; the densest cluster is marked *primary*. Cite the moment closest to the user's specific question.",
        "",
    ]
    for key in sorted(covers):
        meta = concept_meta[key]
        lines.append(f"### {meta['label']}")
        if meta["aliases"]:
            lines.append(f"*Also phrased as: {', '.join(meta['aliases'])}*")
        for v, c in covers[key]:
            lines.append(f"- {concept_links(v, c)}")
        lines.append("")

    only_mentioned = {k: v for k, v in mentions.items() if k not in covers}
    if only_mentioned:
        lines += [
            "## Mentioned only",
            "",
            "Referenced in passing, not deeply taught. Hedge when citing.",
            "",
        ]
        for key in sorted(only_mentioned):
            meta = concept_meta[key]
            lines.append(f"### {meta['label']}")
            if meta["aliases"]:
                lines.append(f"*Also phrased as: {', '.join(meta['aliases'])}*")
            for v, c in only_mentioned[key]:
                lines.append(f"- {concept_links(v, c)}")
            lines.append("")

    indexed = set(covers) | set(mentions)
    not_indexed = sorted(set(concept_meta) - indexed, key=lambda k: concept_meta[k]["label"])
    if not_indexed:
        lines += [
            "## Not yet indexed",
            "",
            "No video in the library covers or mentions these. Use the library-gap template in SKILL.md and point at the listed `canonical_fusion_videos.md` group.",
            "",
        ]
        for key in not_indexed:
            meta = concept_meta[key]
            group = meta["canonical_group"] or "(no group)"
            aliases = f" — also: {', '.join(meta['aliases'])}" if meta["aliases"] else ""
            lines.append(f"- **{meta['label']}** → `canonical_fusion_videos.md` § *{group}*{aliases}")
        lines.append("")

    return "\n".join(lines)


def build_index(videos: list[dict]) -> str:
    lines = [
        "# Fusion 360 Video Library",
        "",
        f"{len(videos)} video{'s' if len(videos) != 1 else ''} indexed. For per-video detail see each `chapters.md`. For concept → video routing use `INDEX_BY_TOPIC.md`.",
        "",
    ]
    for v in videos:
        covered_labels = [
            c["label"] for c in v["concepts"].values() if c["status"] == "covers"
        ]
        lines += [
            f"## [{v['video_id']}] {v['title']}",
            f"**Channel:** {v['uploader']} • **Duration:** {fmt(v['duration'])} • "
            f"[chapters]({v['video_id']}/chapters.md) • [gaps]({v['video_id']}/gaps.md)",
            "",
            f"Covers: {', '.join(covered_labels) if covered_labels else '_nothing at covers threshold_'}",
            "",
        ]
    return "\n".join(lines)


def main() -> None:
    if len(sys.argv) != 2:
        print("Usage: build_index_by_topic.py <library_dir>", file=sys.stderr)
        sys.exit(1)
    library_dir = Path(sys.argv[1])
    videos = load_videos(library_dir)
    if not videos:
        print(f"No concepts.json files found under {library_dir}", file=sys.stderr)
        sys.exit(1)
    (library_dir / "INDEX_BY_TOPIC.md").write_text(build_index_by_topic(videos))
    (library_dir / "INDEX.md").write_text(build_index(videos))
    print(f"Wrote INDEX_BY_TOPIC.md and INDEX.md from {len(videos)} video(s).")


if __name__ == "__main__":
    main()
