"""Compose one portable reading copy from already validated page bodies."""

import base64
import html
from pathlib import Path
import posixpath
import re
from urllib.parse import urlsplit

from .assets import MATH_JS, SITE_CSS
from .models import SiteConfig


MANUAL_CSS = """
@page{margin:18mm 17mm}
body{margin:0 auto;padding:2rem 1.25rem;max-width:50rem}
.cover{padding:12vh 0 8vh;border-top:.45rem solid var(--dk-interactive)}
.cover h1{font-size:clamp(2rem,8vw,4rem);line-height:1.08;overflow-wrap:anywhere}
.cover p,.chapter-label{font-weight:650;color:var(--dk-muted);letter-spacing:.04em}
.contents ol{padding-inline-start:2rem;columns:2;column-gap:2rem}
.contents li{break-inside:avoid;padding:.4rem 0}
.chapter-label{margin:4rem 0 .75rem;border-top:2px solid var(--dk-border);padding-top:1rem}
.prose{min-width:0}
.prose h1{margin-top:0}
.prose img{display:block;margin:1rem auto;max-height:55vh}
.prose pre code{min-width:0;white-space:pre-wrap;overflow-wrap:anywhere}
.prose pre[data-file]::before{content:attr(data-file);display:block;margin-bottom:.6rem;font-weight:bold}
@media(max-width:36rem){.contents ol{columns:1}}
@media print{
  html{font-size:10.5pt}
  body{padding:0;max-width:none;font-size:10.5pt}
  .prose .chapter :is(p,li,td,dd){font-size:10.5pt;line-height:1.45}
  .prose .chapter :is(h2,h3,h4){margin:1.5rem 0 .5rem}
  .prose .chapter p{margin:.65rem 0}
  .prose .chapter :is(pre,.table-scroll){margin:.85rem 0}
  .prose .chapter img{max-height:35vh}
  .prose .chapter .flow svg{max-height:58vh}
  .contents a{text-decoration:none;color:inherit}
  .contents li{border-bottom:1px solid var(--dk-border)}
  .cover{break-after:page;padding-top:25vh}
  .contents ol{columns:1}
  .chapter{break-before:page}
  .chapter-label{margin:0 0 1rem;break-after:avoid}
  .prose h1{font-size:24pt}
  .prose h2{font-size:17pt}
  .prose h3{font-size:14pt}
  .back{display:none}
}
"""


def _data(path: Path, mime: str) -> str:
    return f"data:{mime};base64," + base64.b64encode(path.read_bytes()).decode("ascii")


def _math_assets(output: Path) -> tuple[str, str]:
    vendor = output / "assets/katex"
    css = (vendor / "katex.min.css").read_text(encoding="utf8")
    # Keep one modern font format per face, with no network fallbacks.
    css = re.sub(
        r"src:url\((fonts/[\w.-]+\.woff2)\)[^}]*",
        lambda m: "src:url(" + _data(vendor / m[1], "font/woff2") + ")",
        css,
    )
    script = (vendor / "katex.min.js").read_text(encoding="utf8")
    licence = (vendor / "LICENSE").read_text(encoding="utf8")
    return css, f"<script>/*{licence}*/\n{script}\n{MATH_JS}</script>"


def _chapter(body: str, route: str, ids: dict[str, str], images: dict[str, str]) -> str:
    # Only match tags emitted by render_markdown. Code and prose are escaped.
    def rewrite(match: re.Match[str]) -> str:
        tag, value = match.groups()
        if tag.endswith(" id"):
            return f'<{tag}="{ids[route]}-{value}"'
        link = html.unescape(value)
        if urlsplit(link).scheme:
            return match[0]
        path, marker, anchor = link.partition("#")
        target = posixpath.normpath(posixpath.join(posixpath.dirname(route), path)) if path else route
        if target in ids:
            dest = "#" + ids[target] + ("-" + anchor if anchor else "")
        else:
            dest = images.get(target, target) + marker + anchor
        return f'<{tag}="{html.escape(dest, quote=True)}"'

    return re.sub(r'<(a href|img src|h[1-6] id)="([^"]*)"', rewrite, body)


def write_manual(output: Path, config: SiteConfig, release: str, pages: dict[str, tuple[str, str]], files: set[str]) -> None:
    ids = {route: f"chapter-{n}" for n, route in enumerate(pages, 1)}
    image_types = {".png": "png", ".jpg": "jpeg", ".jpeg": "jpeg", ".svg": "svg+xml",
                   ".gif": "gif", ".webp": "webp", ".avif": "avif"}
    images = {}
    for file in files:
        kind = image_types.get(Path(file).suffix.lower())
        if kind:
            images[file] = _data(output / file, "image/" + kind)
    chapters, contents = [], []
    for n, (route, (title, body)) in enumerate(pages.items(), 1):
        contents.append(f'<li><a href="#{ids[route]}">{html.escape(title)}</a></li>')
        chapters.append(
            f'<article class="chapter" id="{ids[route]}"><div class="chapter-label">Chapter {n}</div>'
            + _chapter(body, route, ids, images)
            + '<a class="back" href="#contents">Back to contents</a></article>'
        )
    css, script = _math_assets(output) if any('class="math-' in body for body in chapters) else ("", "")
    title = html.escape(config.name)
    logo = ""
    if config.logo:
        suffix = Path(config.logo).suffix.lower()
        if suffix in image_types:
            src = _data(output / ("assets/logo" + suffix), "image/" + image_types[suffix])
            logo = f'<img alt="" width="80" src="{src}">'

    document = (
        '<!doctype html><html lang="en" data-theme="light"><head><meta charset="utf-8">'
        '<meta name="viewport" content="width=device-width,initial-scale=1">'
        f'<title>{title} — Manual</title><style>{css}{SITE_CSS}{MANUAL_CSS}</style></head><body>'
        f'<header class="cover">{logo}<p>Documentation · {html.escape(release)}</p><h1>{title}</h1>'
        f'<p>{html.escape(config.description or "")}</p></header>'
        f'<nav class="contents" id="contents"><h2>Contents</h2><ol>{"".join(contents)}</ol></nav>'
        f'<main class="prose">{"".join(chapters)}</main>{script}</body></html>'
    )
    (output / "manual.html").write_text(document, encoding="utf8")
