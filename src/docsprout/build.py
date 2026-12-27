"""Build a complete static documentation site from a project source tree."""

from __future__ import annotations

from dataclasses import dataclass
import html
import json
from pathlib import Path
import posixpath
import re
import shutil
import unicodedata
from urllib.parse import quote, urlsplit

from .manual import write_manual
from .assets import MATH_JS, MATH_JS_HASH, SITE_CSS, SITE_CSS_HASH, SITE_JS, SITE_JS_HASH
from .config import load_config, page_source_path, page_source_reference
from .errors import DocSproutError
from .markdown import render_markdown
from .models import Page
from .safety import prepare_output, staged_output


DEFAULT_CAPABILITIES = (
    ("Offline", "Local assets, no CDN."),
    ("Versioned", "Release history stays browsable."),
    ("KaTeX", "Mathematics renders locally."),
    ("Pascal-ready", "Made for FP and Lazarus docs."),
)
INITIAL_INTRODUCTION = re.compile(r"^(<h1\b[^>]*>.*?</h1>\s*)<p>.*?</p>\s*", re.DOTALL)
# Decorative card icons chosen from the configured card title. Unmatched
# titles cycle through neutral marks so every card keeps a visible anchor.
CARD_ICONS = (
    (("offline", "local", "air-gap", "airgap", "no cdn"), '<path d="M13 2 4 14h6l-1 8 9-12h-6l1-8Z"/>'),
    (("version", "release", "history", "changelog"), '<circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/>'),
    (("katex", "math", "formula", "equation"), '<path d="M17 4H7l5 8-5 8h10"/>'),
    (("pascal", "lazarus", "freepascal", "free pascal"), '<path d="m9 8-5 4 5 4M15 8l5 4-5 4"/>'),
    (("search", "find"), '<circle cx="11" cy="11" r="6"/><path d="m16 16 4 4"/>'),
    (("theme", "style", "colour", "color", "custom"), '<path d="M12 3a9 9 0 1 0 0 18h1a2 2 0 0 0 0-4 2 2 0 0 1 0-4h3a5 5 0 0 0 5-5c0-3-4-5-9-5Z"/><circle cx="7.5" cy="11" r="1"/>'),
    (("api", "reference", "sdk"), '<path d="M8 4H6v16h2M16 4h2v16h-2"/>'),
    (("safe", "secure", "security"), '<path d="M12 3 5 6v6c0 4 3 7 7 9 4-2 7-5 7-9V6Z"/>'),
    (("fast", "speed", "instant", "quick"), '<path d="M4 13a8 8 0 0 1 16 0"/><path d="m12 13 4-4"/><path d="M4 17h16"/>'),
)
NEUTRAL_CARD_ICONS = (
    '<path d="M6 2h8l4 4v16H6z"/><path d="M14 2v4h4"/>',
    '<path d="m12 3 9 5-9 5-9-5Z"/><path d="m3 13 9 5 9-5"/>',
    '<circle cx="12" cy="12" r="9"/><path d="m15.5 8.5-2 5-5 2 2-5Z"/>',
)
BRAND_SVG = (
    '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24">'
    '<path d="M12 18V8" fill="none" stroke="#477949" stroke-linecap="round" stroke-width="1.2"/>'
    '<path d="M12 10c-3.6 0-5.6-2-5.3-5.2 3.3.1 5.3 1.8 5.3 5.2ZM12 8.2c0-3.2 2-5.1 5.3-5.1.3 3.2-1.7 5.1-5.3 5.1Z" fill="#77ad6c" stroke="#477949" stroke-linejoin="round" stroke-width=".45"/>'
    '<path d="M6.3 16h11.4l-1.1 5.1a1 1 0 0 1-1 .8H8.4a1 1 0 0 1-1-.8Z" fill="#e8cf9f" stroke="#806644" stroke-linejoin="round" stroke-width=".7"/>'
    '<ellipse cx="12" cy="16" rx="5.7" ry="1.25" fill="#765139"/></svg>'
)


def _card_icon(index: int, title: str) -> str:
    lowered = title.lower()
    path = next((path for keywords, path in CARD_ICONS if any(keyword in lowered for keyword in keywords)), None)
    if path is None:
        path = NEUTRAL_CARD_ICONS[index % len(NEUTRAL_CARD_ICONS)]
    return (
        '<svg class="card-icon" viewBox="0 0 24 24" aria-hidden="true" focusable="false" fill="none"'
        f' stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round">{path}</svg>'
    )


@dataclass(frozen=True)
class BuildResult:
    page_count: int
    section_count: int
    legacy: bool
    home_document: str
    excluded_count: int = 0
    palette_note: str | None = None
    home_source: str = "docs"


def _identity(page: Page) -> tuple[str, str]:
    return page.source, page.path


def _home_identity(config) -> tuple[str, str]:
    return config.home_source, config.home_document


def _route(page: Page, home: tuple[str, str], pages: tuple[Page, ...]) -> str:
    identity = _identity(page)
    if identity == home:
        return "index.html"
    # Keep docs/index.md reachable whenever a different page owns the site's
    # index route, including an explicit docs page or repository-root README.
    if page.source == "docs" and page.path == "index.md" and home != ("docs", "index.md"):
        return "docs-index.html"
    document = page.path
    if page.source == "docs" and page.path == "README.md" and any(
        item.source == "root" and item.path == "README.md" for item in pages
    ):
        document = "docs/README.md"
    return str(Path(document).with_suffix(".html").as_posix())


def _safe_url(target: str) -> str:
    parsed = urlsplit(target)
    if parsed.scheme and parsed.scheme.lower() not in {"https", "http", "mailto"}:
        raise DocSproutError(f"Markdown: unsafe URL scheme in {target!r}")
    if not parsed.scheme and target.startswith("/"):
        raise DocSproutError(f"Markdown: unsafe local link {target!r}")
    return target


def _relative(source_route: str, target_route: str) -> str:
    return posixpath.relpath(target_route, posixpath.dirname(source_route) or ".")


def _page_navigation(*, page: Page, config, current_route: str, include_context: bool) -> str:
    position = config.pages.index(page)
    links: list[str] = []
    for label, item in (("Previous", config.pages[position - 1] if position else None), ("Next", config.pages[position + 1] if position + 1 < len(config.pages) else None)):
        if item is not None:
            href = html.escape(_relative(current_route, _route(item, _home_identity(config), config.pages)), quote=True)
            context = f'<span class="page-nav-context">{_page_context(item)}</span>' if include_context else ""
            links.append(
                f'<a class="page-{label.lower()}" href="{href}"><small>{label}</small>'
                f'{context}<span>{html.escape(item.title)}</span></a>'
            )
    return f'<nav class="page-navigation" aria-label="Page navigation">{"".join(links)}</nav>' if links else ""


def _page_context(page: Page) -> str:
    location = " / ".join(part for part in (page.section, page.subsection) if part)
    return html.escape(location)


def _page_context_nav(*, page: Page, config, current_route: str) -> str:
    crumbs: list[str] = []
    if page.section:
        target = next((item for item in config.pages if item.section == page.section and item.subsection is None), None)
        if target is None:
            target = next((item for item in config.pages if item.section == page.section), None)
        if target is not None and target != page:
            href = html.escape(_relative(current_route, _route(target, _home_identity(config), config.pages)), quote=True)
            crumbs.append(f'<li><a href="{href}">{html.escape(page.section)}</a></li>')
        else:
            crumbs.append(f"<li><span>{html.escape(page.section)}</span></li>")
    if page.subsection:
        target = next(
            (item for item in config.pages if item.section == page.section and item.subsection == page.subsection),
            None,
        )
        if target is not None and target != page:
            href = html.escape(_relative(current_route, _route(target, _home_identity(config), config.pages)), quote=True)
            crumbs.append(f'<li><a href="{href}">{html.escape(page.subsection)}</a></li>')
        else:
            crumbs.append(f"<li><span>{html.escape(page.subsection)}</span></li>")
    if not crumbs:
        return ""
    return f'<nav class="page-context" aria-label="Breadcrumb"><ol>{"".join(crumbs)}</ol></nav>'


def _hero_title_has_emoji(body: str) -> bool:
    """Return True when the hero heading contains a colour emoji glyph.

    The glassmorphic gradient headline clips the heading text, which drops
    colour bitmap emoji in Chromium and WebKit; emoji-led titles keep solid
    ink so the glyph survives.
    """
    opening = body.find("<h1")
    if opening < 0:
        return False
    start = body.find(">", opening)
    if start < 0:
        return False
    end = body.find("</h1>", start)
    if end < 0:
        return False
    text = re.sub(r"<[^>]*>", "", body[start + 1 : end])
    return any(unicodedata.category(character) == "So" for character in text)


def _hero_actions(*, config, current_route: str) -> str:
    """Derive the home-page call to action from navigation and repository metadata."""
    links: list[str] = []
    target = next((item for item in config.pages if _identity(item) != _home_identity(config)), None)
    if target is not None:
        href = html.escape(_relative(current_route, _route(target, _home_identity(config), config.pages)), quote=True)
        links.append(f'<a class="hero-primary" href="{href}">Get started</a>')
    repository = config.repository_url or ""
    if urlsplit(repository).scheme.lower() in {"http", "https"}:
        links.append(f'<a class="hero-secondary" href="{html.escape(repository, quote=True)}">Repository</a>')
    return f'<div class="hero-actions">{"".join(links)}</div>' if links else ""


def _shell(*, body: str, headings: tuple[tuple[int, str, str], ...], page: Page, config, current_route: str, version_options: str, banner: str | None, logo: str | None, release: str, custom_css: bool = False) -> str:
    navigation_sections: list[str] = []
    expanded_groups = set(getattr(config, "expanded_groups", ()))
    for section in dict.fromkeys(item.section for item in config.pages):
        section_items: list[str] = []
        seen_groups: set[str] = set()
        section_pages = [item for item in config.pages if item.section == section]
        for item in section_pages:
            if item.subsection is None:
                is_current = item == page
                active_class = "active" if is_current else ""
                aria_current = ' aria-current="page"' if is_current else ""
                href = html.escape(_relative(current_route, _route(item, _home_identity(config), config.pages)), quote=True)
                section_items.append(
                    f'<a class="{active_class}" href="{href}"{aria_current}>{html.escape(item.title)}</a>'
                )
                continue
            if item.subsection in seen_groups:
                continue
            seen_groups.add(item.subsection)
            group_pages = [entry for entry in section_pages if entry.subsection == item.subsection]
            group_links: list[str] = []
            group_active = False
            for entry in group_pages:
                is_current = entry == page
                group_active = group_active or is_current
                active_class = "active" if is_current else ""
                aria_current = ' aria-current="page"' if is_current else ""
                href = html.escape(_relative(current_route, _route(entry, _home_identity(config), config.pages)), quote=True)
                group_links.append(
                    f'<a class="{active_class}" href="{href}"{aria_current}>{html.escape(entry.title)}</a>'
                )
            is_open = group_active or (section, item.subsection) in expanded_groups
            open_attribute = " open" if is_open else ""
            section_items.append(
                f'<details class="nav-group"{open_attribute}>'
                f'<summary><span>{html.escape(item.subsection)}</span></summary>'
                f'<div class="nav-group-links">{"".join(group_links)}</div>'
                f"</details>"
            )
        navigation_sections.append(f'<h2>{html.escape(section)}</h2>{"".join(section_items)}')
    nav = "".join(navigation_sections)
    banner_html = f'<img class="banner" src="{html.escape(banner, quote=True)}" alt="{html.escape(config.banner_alt or "", quote=True)}">' if banner else ""
    style = f"--dk-accent:{config.accent};--dk-accent-secondary:{config.accent_secondary}"
    palette_style = f"<style>{config.palette.stylesheet()}</style>" if config.palette else ""
    brand_mark = BRAND_SVG.replace("<svg ", '<svg class="brand-mark" aria-hidden="true" focusable="false" ', 1)
    brand_identity = f'<img class="brand-logo" src="{html.escape(_relative(current_route, logo), quote=True)}" alt="" aria-hidden="true">' if logo else brand_mark
    homepage = _identity(page) == _home_identity(config)
    if homepage and not config.homepage.show_introduction:
        body = INITIAL_INTRODUCTION.sub(r"\1", body)
    cards = config.homepage.capabilities if config.homepage.capabilities is not None else DEFAULT_CAPABILITIES
    capability_strip = ""
    if homepage and config.homepage.show_capabilities and cards:
        card_html = "".join(
            f"<li>{_card_icon(index, title)}<strong>{html.escape(title)}</strong><span>{html.escape(description)}</span></li>"
            for index, (title, description) in enumerate(cards)
        )
        capability_strip = f'<ul class="capability-strip" data-card-count="{len(cards)}" aria-label="{html.escape(config.name)} capabilities">{card_html}</ul>'
    release_context = f'<aside class="release-context" aria-label="Release context"><strong>Release</strong><span>{html.escape(release)}</span></aside>' if homepage and config.homepage.show_release_context else ""
    hero = ""
    if homepage:
        title_end = body.find("</h1>")
        opening_end = title_end + len("</h1>") if title_end >= 0 else 0
        if opening_end:
            paragraph_start = body.find("<p>", opening_end)
            if paragraph_start >= 0 and not body[opening_end:paragraph_start].strip():
                closing = body.find("</p>", paragraph_start)
                if closing >= 0:
                    opening_end = closing + len("</p>")
        actions = _hero_actions(config=config, current_route=current_route)
        if opening_end or actions or release_context:
            art = f'<div class="hero-figure">{banner_html}</div>' if banner_html else ""
            emoji = " hero-emoji" if _hero_title_has_emoji(body) else ""
            hero = f'<div class="hero{" hero-art" if banner_html else ""}{emoji}">{art}<div class="hero-copy">{release_context}{body[:opening_end]}{actions}</div></div>'
            body = body[opening_end:]
    if capability_strip:
        body = capability_strip + body
    toc_links = "".join(
        f'<a class="toc-level-{level}" href="#{html.escape(identifier, quote=True)}">{html.escape(text)}</a>'
        for level, text, identifier in headings if level > 1
    )
    toc = f'<p class="toc-title">On this page</p>{toc_links}' if toc_links else '<p class="toc-title">Documentation</p><p class="toc-empty-copy">Browse the sections in the navigation.</p>'
    if not homepage:
        context = _page_context_nav(page=page, config=config, current_route=current_route)
        if toc_links:
            inline_toc = f'<details class="inline-toc"><summary>On this page</summary><nav aria-label="Page outline">{toc_links}</nav></details>'
            before_title, title_end, after_title = body.partition("</h1>")
            body = before_title + title_end + inline_toc + after_title if title_end else inline_toc + body
        body = context + body
    page_navigation = _page_navigation(page=page, config=config, current_route=current_route, include_context=not homepage)
    footer_links = "".join(f'<a href="{html.escape(url, quote=True)}">{html.escape(label)}</a>' for label, url in config.project_links)
    footer = (
        f'<footer class="site-footer"><span>{html.escape(config.footer or config.name)}</span>'
        f"{footer_links}"
        '<a class="back-to-top" href="#content">Back to top</a></footer>'
    )
    display_toggle = '<button class="display-toggle" type="button" aria-expanded="false" aria-controls="header-controls"><svg viewBox="0 0 16 16" width="16" height="16" aria-hidden="true" focusable="false"><path d="M2 4h7M13 4h1M2 8h2M8 8h6M2 12h8" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round"/><circle cx="11" cy="4" r="1.75" fill="none" stroke="currentColor" stroke-width="1.5"/><circle cx="6" cy="8" r="1.75" fill="none" stroke="currentColor" stroke-width="1.5"/><circle cx="12" cy="12" r="1.75" fill="none" stroke="currentColor" stroke-width="1.5"/></svg><span>Display</span></button>'
    style_control = '<label class="header-control"><span>Style</span><select id="visual-theme" aria-label="Documentation visual theme"><option value="classic">Classic</option><option value="paper">Paper</option><option value="e-ink">E-ink</option><option value="glassmorphic">Glassmorphic</option></select></label>' if config.style_picker else ''
    # A single release has nothing to switch to.
    version_control = f'<label class="header-control"><span>Version</span><select id="version-select" data-route="{html.escape(current_route, quote=True)}" aria-label="Documentation version">{version_options}</select></label>' if version_options.count("<option") > 1 else ''
    header_controls = f'''<div class="header-controls" id="header-controls" aria-label="Site controls">{version_control}{style_control}<label class="header-control"><span>Mode</span><select id="theme-select" aria-label="Colour theme"><option value="system">System</option><option value="light">Light</option><option value="dark">Dark</option></select></label></div>'''
    main_context = ' data-homepage="true"' if homepage else ' data-homepage="false"'
    theme_bootstrap = """<script>try{const root=document.documentElement,readStored=(primary,legacy)=>{const value=localStorage.getItem(primary);if(value!==null)return value;const previous=localStorage.getItem(legacy);if(previous!==null){localStorage.setItem(primary,previous);localStorage.removeItem(legacy);return previous}return null},theme=readStored('docsprout-theme','dockit-fp-theme');if(theme==='light'||theme==='dark')root.dataset.theme=theme;STYLE}catch(_){}</script>"""
    # A remembered visitor style applies only while the site offers the picker.
    stored_style = "const visualTheme=readStored('docsprout-visual-theme','dockit-fp-visual-theme');if(['classic','paper','e-ink','glassmorphic'].includes(visualTheme))root.dataset.visualTheme=visualTheme" if config.style_picker else ""
    theme_bootstrap = theme_bootstrap.replace("STYLE", stored_style)
    custom_css_link = f'<link rel="stylesheet" href="{html.escape(_relative(current_route, "assets/custom.css"), quote=True)}">' if custom_css else ""
    home_route = html.escape(_relative(current_route, "index.html"), quote=True)
    brand = f'<a class="brand" href="{home_route}">{brand_identity}<span>{html.escape(config.name)}</span> <em>docs</em></a>'
    if version_control:
        brand = (
            f'<div class="brand-row">{brand}<span class="mobile-version">'
            f'<span class="visually-hidden">Version </span>{html.escape(release)}</span></div>'
        )
    search_index_route = html.escape(_relative(current_route, "search-index.json"), quote=True)
    site_css_route = html.escape(f"{_relative(current_route, 'assets/site.css')}?v={SITE_CSS_HASH}", quote=True)
    katex_css_route = html.escape(_relative(current_route, "assets/katex/katex.min.css"), quote=True)
    katex_js_route = html.escape(_relative(current_route, "assets/katex/katex.min.js"), quote=True)
    math_js_route = html.escape(f"{_relative(current_route, 'assets/math.js')}?v={MATH_JS_HASH}", quote=True)
    site_js_route = html.escape(f"{_relative(current_route, 'assets/site.js')}?v={SITE_JS_HASH}", quote=True)
    favicon = "data:image/svg+xml," + quote(BRAND_SVG, safe="")
    document_head = (
        f'<!doctype html><html lang="en" data-visual-theme="{html.escape(config.theme_style, quote=True)}"'
        f' data-content-width="{html.escape(config.content_width, quote=True)}" style="{style}"><head>'
        '<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
        f'<meta name="description" content="{html.escape(config.description, quote=True)}">'
        f"<title>{html.escape(page.title)} — {html.escape(config.name)}</title>"
        f'<link rel="icon" href="{favicon}">'
        f"{theme_bootstrap}"
        f'<link rel="stylesheet" href="{site_css_route}">'
        f"{palette_style}"
        f'<link rel="stylesheet" href="{katex_css_route}">'
        f"{custom_css_link}"
        "</head><body>"
    )
    # Keep the skip link in WebKit's sequential navigation even when links are skipped.
    site_header = (
        '<a class="skip-link" href="#content" tabindex="0">Skip to content</a>'
        '<div class="reading-progress" aria-hidden="true"><span></span></div>'
        '<header class="site-header"><div class="topbar">'
        f'{brand}'
        '<div class="search-control">'
        '<input id="search" type="search" placeholder="Search docs"'
        ' aria-label="Search documentation, commands, and versions" aria-controls="search-results"'
        ' aria-describedby="search-help" aria-expanded="false" autocomplete="off"'
        f' data-search-index="{search_index_route}">'
        '<kbd aria-hidden="true" title="Press / to search">/</kbd>'
        '<span id="search-help" class="visually-hidden">Type to search. Use the arrow keys to move'
        ' through results, Enter to open, and Escape to close.</span>'
        '<div id="search-results" class="search-results" role="region"'
        ' aria-label="Search results" aria-live="polite" hidden></div></div>'
        f"{display_toggle}{header_controls}"
        '</div></header>'
    )
    mobile_navigation = f'<details class="mobile-nav"><summary>Browse documentation</summary><nav aria-label="Documentation navigation">{nav}</nav></details>'
    shell_class = "shell" if homepage or toc_links else "shell shell-no-toc"
    toc_aside = f'<aside class="toc" aria-label="On this page">{toc}</aside>' if homepage or toc_links else ""
    document_body = (
        f'<div class="{shell_class}"><nav class="sidebar" aria-label="Documentation navigation">{nav}</nav>'
        f'<main class="prose" id="content" tabindex="-1"{main_context}>{hero}{body}{page_navigation}</main>'
        f'{toc_aside}</div>'
    )
    document_close = (
        f"{footer}"
        f'<script src="{katex_js_route}"></script>'
        f'<script src="{math_js_route}"></script>'
        f'<script src="{site_js_route}"></script>'
        "</body></html>"
    )
    return "".join((document_head, site_header, mobile_navigation, document_body, document_close))


def detect_route_collisions(pages: tuple[Page, ...], home: str | tuple[str, str]) -> None:
    """Reject documented pages whose generated routes would overwrite each other.

    Exact collisions are deterministic on every platform. Case-insensitive
    collisions are also rejected because supported hosts include
    case-insensitive filesystems; a site that builds on Linux must not
    silently break when deployed to GitHub Pages or a Windows/macOS host.
    """
    home_identity = ("docs", home) if isinstance(home, str) else home
    owners: dict[str, str] = {}
    for page in pages:
        route = _route(page, home_identity, pages)
        for key in (route, route.casefold()):
            owner = owners.get(key)
            if owner is not None and owner != page.path:
                raise DocSproutError(
                    f"Generated route collision: {route!r} is produced by both {owner!r} and {page.path!r}. "
                    "Rename or move one of the listed Markdown documents so every published route is unique."
                )
            owners[key] = page.path


def build_site(
    *, root: Path, output: Path, release: str, versions: tuple[tuple[str, str], ...] = (),
    require_listed_documents: bool = True, manual: bool = False,
) -> BuildResult:
    """Build one release. `root` is never used as an output location."""
    with staged_output(output) as staging:
        return _build_site(
            root=root, output=staging, release=release, versions=versions,
            require_listed_documents=require_listed_documents, manual=manual,
        )


def _build_site(
    *, root: Path, output: Path, release: str, versions: tuple[tuple[str, str], ...],
    require_listed_documents: bool, manual: bool,
) -> BuildResult:
    """Render into an unpublished staging directory."""
    root, output = root.resolve(), output.resolve()
    config = load_config(root, require_listed_documents=require_listed_documents)
    home_identity = _home_identity(config)
    routes = {_identity(item): _route(item, home_identity, config.pages) for item in config.pages}
    detect_route_collisions(config.pages, home_identity)
    if manual and any(path.casefold() == "manual.html" for path in routes.values()):
        raise DocSproutError("manual.html is already a page. Rename it before using --manual.")
    chapters: dict[str, tuple[str, str]] = {}
    prepare_output(output)
    assets = output / "assets"
    assets.mkdir()
    (assets / "site.css").write_text(SITE_CSS, encoding="utf-8")
    (assets / "site.js").write_text(SITE_JS, encoding="utf-8")
    (assets / "math.js").write_text(MATH_JS, encoding="utf-8")
    shutil.copytree(Path(__file__).parent / "vendor" / "katex", assets / "katex")
    banner = None
    if config.banner:
        suffix = Path(config.banner).suffix.lower()
        banner = f"assets/banner{suffix}"
        shutil.copyfile(root / config.banner, output / banner)
    logo = None
    if config.logo:
        suffix = Path(config.logo).suffix.lower()
        logo = f"assets/logo{suffix}"
        shutil.copyfile(root / config.logo, output / logo)
    custom_css_route = None
    if config.custom_css:
        custom_css_route = "assets/custom.css"
        shutil.copyfile(root / config.custom_css, output / custom_css_route)
    source_documents = {page_source_reference(page): _identity(page) for page in config.pages}
    content_assets: dict[str, str] = {}
    # Resolve cross-page fragments against the same source text we render.
    sources = {}
    anchors = {}
    for page in config.pages:
        source = page_source_path(root, page).read_text(encoding="utf-8")
        sources[page] = source
        rendered = render_markdown(source, lambda target: target, source_name=page_source_reference(page))
        anchors[_identity(page)] = {identifier for _, _, identifier in rendered.headings}

    entries: list[dict[str, object]] = []
    for page, source in sources.items():
        current_source = page_source_reference(page)
        page_identity = _identity(page)
        current_route = routes[page_identity]
        def resolve(target: str) -> str:
            target = _safe_url(target)
            parsed = urlsplit(target)
            if parsed.scheme:
                return target
            if target.startswith("#"):
                if target[1:] not in anchors[page_identity]:
                    raise DocSproutError(f"{current_source}: heading fragment {target} does not exist in {current_source}")
                return target
            document, marker, fragment = target.partition("#")
            requested_source = posixpath.normpath(posixpath.join(posixpath.dirname(current_source), document)) if document else current_source
            if requested_source == ".." or requested_source.startswith("../"):
                raise DocSproutError(f"Markdown: unsafe local link {target!r}")
            requested_identity = source_documents.get(requested_source)
            if requested_identity not in routes:
                if requested_source == "README.md" or not requested_source.startswith("docs/"):
                    raise DocSproutError(f"Markdown: unsafe local link {target!r}")
                source_asset = root / requested_source
                if requested_source.lower().endswith(".md"):
                    if source_asset.is_file():
                        raise DocSproutError(
                            f"{current_source}: link to unpublished Markdown {document!r}; add it to the navigation layout"
                        )
                    raise DocSproutError(f"{current_source}: linked Markdown page {document!r} does not exist")
                try:
                    resolved_asset = source_asset.resolve()
                except OSError as error:
                    raise DocSproutError(f"{current_source}: linked asset {document!r} cannot be resolved") from error
                if not resolved_asset.is_relative_to(root) or not resolved_asset.is_file():
                    raise DocSproutError(f"{current_source}: linked asset {document!r} does not exist")
                asset_route = content_assets.get(requested_source)
                if asset_route is None:
                    asset_route = f"assets/content/{requested_source.removeprefix('docs/')}"
                    destination = output / asset_route
                    destination.parent.mkdir(parents=True, exist_ok=True)
                    shutil.copyfile(resolved_asset, destination)
                    content_assets[requested_source] = asset_route
                return _relative(current_route, asset_route) + (marker + fragment if marker else "")
            if marker and fragment not in anchors[requested_identity]:
                raise DocSproutError(
                    f"{current_source}: heading fragment #{fragment} does not exist in {requested_source}"
                )
            url = _relative(current_route, routes[requested_identity])
            return url + (marker + fragment if marker else "")
        rendered = render_markdown(source, resolve, source_name=current_source)
        if manual:
            chapters[current_route] = (page.title, rendered.html)
        path = output / current_route
        path.parent.mkdir(parents=True, exist_ok=True)
        page_banner = banner if page_identity == home_identity and config.homepage.show_banner else None
        if versions:
            global_current_route = f"{release}/{current_route}"
            version_options = "".join(
                f'<option value="{html.escape(_relative(global_current_route, target), quote=True)}"{" selected" if item_release == release else ""}>{html.escape(item_release)}</option>'
                for item_release, target in versions
            )
        else:
            version_options = f'<option value="index.html">{html.escape(release)}</option>'
        path.write_text(_shell(body=rendered.html, headings=rendered.headings, page=page, config=config, current_route=current_route, version_options=version_options, banner=page_banner, logo=logo, release=release, custom_css=custom_css_route is not None), encoding="utf-8")
        entry: dict[str, object] = {"title": rendered.title, "section": page.section, "url": current_route, "text": rendered.text}
        if rendered.sections:
            entry["sections"] = rendered.sections
        entries.append(entry)
    if manual:
        write_manual(output, config, release, chapters, set(content_assets.values()))
    if versions:
        # Load only the selected release's routes, even when opened from disk.
        destinations = {routes[key]: sorted(ids) for key, ids in anchors.items()}
        (assets / "routes.js").write_text(
            "document.currentScript.routes=" + json.dumps(destinations, separators=(",", ":")) + ";\n",
            encoding="utf-8",
        )
    index = {"schema_version": 1, "entries": entries}
    # Encode as data, never interpolate Markdown directly into executable code.
    (assets / "search-data.js").write_text(
        "document.currentScript.searchData=" + json.dumps(index, separators=(",", ":")) + ";\n",
        encoding="utf-8",
    )
    (output / "search-index.json").write_text(json.dumps(index, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    (output / "release.json").write_text(json.dumps({"schema_version": 1, "release": release, "page_count": len(entries)}, indent=2) + "\n", encoding="utf-8")
    return BuildResult(
        len(entries), len({page.section for page in config.pages}), config.legacy,
        config.home_document, len(config.excluded_documents),
        config.palette.note if config.palette else None, config.home_source,
    )
