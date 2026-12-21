"""Read-only publication-readiness diagnostics for DocSprout projects."""

from __future__ import annotations

from dataclasses import dataclass
import json
from pathlib import Path
import posixpath
import re
from urllib.parse import urlsplit

from .config import CONFIG_FILENAME, load_config, page_source_path, page_source_reference
from .markdown import DEFINITION_DESCRIPTION, HEADING, HR, IMAGE, LINK as _LINK, LIST_ITEM, TABLE_SEPARATOR, heading_anchor, mask_protected_spans, render_markdown
from .models import SiteConfig


# Share the renderer's link grammar; only exclude the image prefix.
LINK = re.compile(r"(?<!!)" + _LINK.pattern)
SAFE_EXTERNAL_SCHEMES = {"http", "https", "mailto"}


@dataclass(frozen=True)
class Finding:
    code: str
    severity: str
    file: str
    line: int
    message: str
    detail: str
    target: str | None = None


@dataclass(frozen=True)
class AuditResult:
    pages: int
    findings: tuple[Finding, ...]
    excluded_documents: int = 0
    excluded_paths: tuple[str, ...] = ()

    @property
    def errors(self) -> int:
        return sum(finding.severity == "error" for finding in self.findings)

    @property
    def warnings(self) -> int:
        return sum(finding.severity == "warning" for finding in self.findings)


@dataclass(frozen=True)
class _AuditPage:
    path: str
    source: str
    headings: tuple[tuple[int, str, str], ...]
    text: str
    code_lines: frozenset[int] = frozenset()


def _load_pages(root: Path) -> tuple[tuple[_AuditPage, ...], int, SiteConfig]:
    config = load_config(root)
    pages: list[_AuditPage] = []
    for page in config.pages:
        source = page_source_path(root, page).read_text(encoding="utf-8")
        reference = page_source_reference(page)
        rendered = render_markdown(source, lambda target: target, source_name=reference)
        pages.append(_AuditPage(page.path, reference, rendered.headings, source, rendered.code_lines))
    return tuple(pages), len(config.excluded_documents), config


def _finding(code: str, severity: str, page: _AuditPage, line: int, message: str, detail: str, target: str | None = None) -> Finding:
    return Finding(code, severity, page.source, line, message, detail, target)


def _is_external(target: str) -> bool:
    return urlsplit(target).scheme.lower() in SAFE_EXTERNAL_SCHEMES


def _source_target(page: _AuditPage, document: str) -> str:
    return posixpath.normpath(posixpath.join(posixpath.dirname(page.source), document))


def _is_safe_document_reference(reference: str) -> bool:
    return reference == "README.md" or reference.startswith("docs/")


def _is_safe_local_file(root: Path, reference: str) -> bool:
    try:
        candidate = (root / Path(reference)).resolve()
    except OSError:
        return False
    return candidate.is_relative_to(root) and candidate.is_file()


def _missing_local_asset(page: _AuditPage, line: int, target: str, root: Path) -> Finding | None:
    """Report a local reference that cannot be published as a content asset."""
    requested_source = _source_target(page, target.partition("#")[0])
    if _is_safe_document_reference(requested_source) and _is_safe_local_file(root, requested_source):
        return None
    return _finding(
        "DK004", "error", page, line, "Missing local image or asset",
        "Add the asset under the documentation content path or correct the reference.", target,
    )


def _audit_link(page: _AuditPage, line: int, target: str, pages: dict[str, _AuditPage], root: Path) -> Finding | None:
    parsed = urlsplit(target)
    if _is_external(target):
        return None
    if parsed.scheme or target.startswith("/"):
        return _finding("DK005", "error", page, line, "Unsafe local link", "Use an https, http or mailto URL, or a repository-local documentation path.", target)
    document, marker, fragment = target.partition("#")
    if not document and marker:
        requested_source = page.source
    elif document.lower().endswith(".md"):
        requested_source = _source_target(page, document)
    else:
        return _missing_local_asset(page, line, target, root)
    if not _is_safe_document_reference(requested_source):
        return _finding("DK005", "error", page, line, "Local link escapes documentation paths", "Use a published docs page or the repository README.", target)
    target_page = pages.get(requested_source)
    if target_page is None:
        if (root / Path(requested_source)).is_file():
            return _finding("DK002", "error", page, line, "Link targets unpublished Markdown", "The Markdown file exists but is not in the navigation layout.", target)
        return _finding("DK001", "error", page, line, "Broken local page link", "The target is not part of the published documentation.", target)
    if marker and fragment not in {identifier for _level, _text, identifier in target_page.headings}:
        return _finding("DK003", "error", page, line, "Broken heading anchor", "The published page does not contain that heading anchor.", target)
    return None


def _audit_image(page: _AuditPage, line: int, alt: str, target: str, root: Path) -> list[Finding]:
    findings: list[Finding] = []
    if not alt.strip():
        findings.append(_finding("DK101", "warning", page, line, "Image has no alternative text", "Add concise text that conveys the image's meaning.", target))
    if _is_external(target):
        return findings
    parsed = urlsplit(target)
    if parsed.scheme or target.startswith("/"):
        findings.append(_finding("DK005", "error", page, line, "Unsafe local asset link", "Use an https, http or mailto URL, or a repository-local documentation path.", target))
        return findings
    asset = target.partition("#")[0]
    if not asset:
        return findings
    finding = _missing_local_asset(page, line, target, root)
    if finding is not None:
        findings.append(finding)
    return findings


def _visible_prose_lines(source: str, code_lines: frozenset[int] = frozenset()) -> list[str]:
    """Mask protected spans after joining the same prose lines the renderer joins.

    *code_lines* comes from the renderer, so fenced code is skipped exactly
    where the renderer treats it as code.
    """
    lines = source.splitlines()
    visible = [""] * len(lines)
    paragraph: list[int] = []
    inside_display_math = False
    inside_table = False

    def flush() -> None:
        if paragraph:
            masked = mask_protected_spans("\n".join(lines[index] for index in paragraph)).split("\n")
            for index, value in zip(paragraph, masked):
                visible[index] = value
            paragraph.clear()

    for index, line in enumerate(lines):
        if inside_display_math:
            if line.strip() == "$$":
                inside_display_math = False
            continue
        if index in code_lines:
            flush()
            continue
        if line.strip() == "$$":
            flush()
            inside_display_math = True
            continue
        if inside_table or ("|" in line and index + 1 < len(lines) and TABLE_SEPARATOR.match(lines[index + 1])):
            flush()
            inside_table = index + 1 < len(lines) and "|" in lines[index + 1] and bool(lines[index + 1].strip())
            visible[index] = mask_protected_spans(line)
            continue
        if not line.strip():
            flush()
            continue
        quoted = line.lstrip().startswith(">")
        if paragraph and quoted != lines[paragraph[0]].lstrip().startswith(">"):
            flush()
        separate = HEADING.match(line) or HR.match(line) or LIST_ITEM.match(line) or DEFINITION_DESCRIPTION.match(line)
        if separate:
            flush()
        paragraph.append(index)
        if HEADING.match(line) or HR.match(line) or DEFINITION_DESCRIPTION.match(line) or (quoted and line.strip() == ">"):
            flush()
    flush()
    return visible


def _writing_feedback(page: _AuditPage, lines: list[str], headings: list[int]) -> list[Finding]:
    """Offer editorial hints only on request. Preserve original file locations."""
    feedback = []
    for number, line in enumerate(lines, 1):
        for link in LINK.finditer(line):
            if link.group(1).strip().casefold() in {"here", "click here", "read more", "more"}:
                feedback.append(_finding("DK105", "warning", page, number, "Vague link text",
                                         "Name the destination or action, such as ‘Install the CLI’.", link.group(1)))
        for image in IMAGE.finditer(line):
            if image.group(1).strip().casefold() in {"image", "screenshot", "photo", "diagram", "picture"}:
                feedback.append(_finding("DK106", "warning", page, number, "Generic image description",
                                         "Describe what the reader should learn from this image.", image.group(1)))
    starts = headings if headings[:1] == [1] else [1, *headings]
    for start, end in zip(starts, starts[1:] + [len(lines) + 1]):
        words = sum(len(line.split()) for line in lines[start - 1:end - 1])
        if words > 500:
            feedback.append(_finding("DK107", "warning", page, start, f"Long section (about {words} words)",
                                     "Consider a subheading where the reader starts a new task."))
    return feedback


def _audit_page(page: _AuditPage, pages: dict[str, _AuditPage], root: Path, writing: bool) -> list[Finding]:
    findings: list[Finding] = []
    structural_findings: list[Finding] = []
    inside_display_math = False
    previous_level: int | None = None
    anchors: set[str] = set()
    heading_lines: list[int] = []
    for line_number, source_line in enumerate(page.text.splitlines(), start=1):
        if inside_display_math:
            if source_line.strip() == "$$":
                inside_display_math = False
            continue
        if line_number - 1 in page.code_lines:
            continue
        if source_line.strip() == "$$":
            inside_display_math = True
        elif HEADING.match(source_line):
            heading_lines.append(line_number)
    for (level, text, _identifier), line_number in zip(page.headings, heading_lines):
        anchor = heading_anchor(text)
        if anchor in anchors:
            structural_findings.append(_finding("DK103", "warning", page, line_number, "Duplicate heading anchor", "Rename one heading. Anchors that share the same text receive a numeric suffix and stay ambiguous to link.", anchor))
        anchors.add(anchor)
        if previous_level is not None and level > previous_level + 1:
            structural_findings.append(_finding("DK102", "warning", page, line_number, f"Heading level jumps from H{previous_level} to H{level}", "Use an intermediate heading level when it represents document structure."))
        previous_level = level
    lines = _visible_prose_lines(page.text, page.code_lines)
    for line_number, visible in enumerate(lines, start=1):
        matches = [(match.start(), "image", match) for match in IMAGE.finditer(visible)]
        matches.extend((match.start(), "link", match) for match in LINK.finditer(visible))
        for _position, kind, match in sorted(matches, key=lambda item: item[0]):
            if kind == "image":
                findings.extend(_audit_image(page, line_number, match.group(1), match.group(2).strip(), root))
            else:
                finding = _audit_link(page, line_number, match.group(2).strip(), pages, root)
                if finding is not None:
                    findings.append(finding)
    findings.extend(structural_findings)
    if writing:
        findings.extend(_writing_feedback(page, lines, heading_lines))
    return findings


def audit_project(root: Path, *, writing: bool = False) -> AuditResult:
    """Audit the configured public pages without modifying the project."""
    root = root.resolve()
    page_list, excluded, config = _load_pages(root)
    pages = {page.source: page for page in page_list}
    findings = [finding for page in page_list for finding in _audit_page(page, pages, root, writing)]
    if config.palette and config.palette.note:
        config_file = f"docs/{config.config_filename or CONFIG_FILENAME}"
        findings.append(
            Finding(
                "DK104", "warning", config_file, 0,
                "Accent colour fails WCAG AA contrast on light pages",
                config.palette.note,
            )
        )
    return AuditResult(pages=len(page_list), findings=tuple(findings), excluded_documents=excluded,
                       excluded_paths=config.excluded_documents)


def format_text(result: AuditResult) -> str:
    """Return concise, stable human-readable audit output."""
    lines = ["DocSprout documentation audit", ""]
    for severity, label in (("error", "ERRORS"), ("warning", "WARNINGS")):
        findings = [finding for finding in result.findings if finding.severity == severity]
        if not findings:
            continue
        lines.extend((label, ""))
        for finding in findings:
            location = f"{finding.file}:{finding.line}" if finding.line else finding.file
            target = f": {finding.target}" if finding.target else ""
            lines.extend((f"{finding.code} {location}", f"{finding.message}{target}", finding.detail, ""))
    lines.extend(("Summary", f"  Pages audited: {result.pages}", f"  Errors: {result.errors}", f"  Warnings: {result.warnings}"))
    if result.excluded_documents:
        lines.append(f"  Unpublished Markdown files: {result.excluded_documents}")
    lines.extend(("", "Ready to publish." if not result.errors else "Audit found publication problems.", "External URLs were not network-checked."))
    return "\n".join(lines)


def format_json(result: AuditResult) -> str:
    """Return deterministic machine-readable audit diagnostics."""
    return json.dumps({
        "schema_version": 1,
        "pages": result.pages,
        "errors": result.errors,
        "warnings": result.warnings,
        "findings": [
            {
                "code": finding.code,
                "severity": finding.severity,
                "file": finding.file,
                "line": finding.line,
                "message": finding.message,
                **({"target": finding.target} if finding.target is not None else {}),
            }
            for finding in result.findings
        ],
    }, ensure_ascii=False, indent=2)
