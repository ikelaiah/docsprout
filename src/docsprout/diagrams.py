"""Offline SVG flowcharts. Each stage fans out from or joins a single node."""

from html import escape
from textwrap import wrap

from .errors import DocSproutError


def render_diagram(source: str, location: str) -> str:
    """Draw a small top-to-bottom flow without runtime layout dependencies."""
    stages = [[label.strip() for label in stage.split("|")] for stage in source.split("->")]
    if not 2 <= len(stages) <= 16:
        raise DocSproutError(f"{location}: diagram needs 2 to 16 stages separated by ->")
    for i, stage in enumerate(stages):
        if len(stage) > 4 or any(not 1 <= len(label) <= 64 for label in stage):
            raise DocSproutError(f"{location}: diagram stages need 1–4 labels of 1–64 characters each")
        if i and len(stage) > 1 and len(stages[i - 1]) > 1:
            raise DocSproutError(f"{location}: diagram needs a single step between parallel stages")

    width = 224 * max(map(len, stages))
    description = ", then ".join(" and ".join(stage) for stage in stages)
    nodes, edges = [], []
    y = 8
    previous = []
    for stage in stages:
        labels = [wrap(label, width=14) for label in stage]
        height = 36 + 20 * max(map(len, labels))
        centres = [width * (2 * i + 1) // (2 * len(stage)) for i in range(len(stage))]
        for x, lines in zip(centres, labels):
            for start in previous:
                edges.append(f'<path d="M{start} {y-48} C{start} {y-26} {x} {y-26} {x} {y-8}"/>')
                edges.append(f'<polygon points="{x-5},{y-10} {x+5},{y-10} {x},{y}"/>')
            nodes.append(f'<rect x="{x-104}" y="{y}" width="208" height="{height}" rx="10"/>')
            baseline = y + height // 2 - 10 * (len(lines) - 1) + 5
            for i, line in enumerate(lines):
                nodes.append(f'<text x="{x}" y="{baseline + i * 20}">{escape(line)}</text>')
        previous = centres
        y += height + 48

    return (
        f'<figure class="flow"><svg role="img" aria-label="{escape(description)}" '
        f'viewBox="0 0 {width} {y-40}" width="{width}">'
        + "".join(edges + nodes) + "</svg></figure>"
    )
