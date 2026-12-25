"""Resolve documentation sources independently of the navigation format."""

from __future__ import annotations

import difflib
from pathlib import Path

from .errors import DocSproutError
from .models import Page


def safe_document_path(value: object, source_name: str) -> str:
    if not isinstance(value, str) or not value or Path(value).is_absolute():
        raise DocSproutError(f"{source_name}: path must be a non-empty relative path")
    path = Path(value)
    if any(part in {"", ".", ".."} for part in path.parts) or path.suffix.lower() != ".md":
        raise DocSproutError(f"{source_name}: invalid Markdown path {value!r}")
    return path.as_posix()


def _missing_page_message(docs: Path, path: str, section: str, *, root_readme: bool) -> str:
    """Offer a correction only for a single close match in the expected folder."""
    location = "README.md" if root_readme else f"docs/{path}"
    message = f"navigation page {path!r} does not exist in section {section!r}."
    fallback = f"{message} Create {location} or correct its path."
    if root_readme:
        return fallback
    expected = docs / path
    try:
        if not expected.parent.resolve().is_relative_to(docs.resolve()):
            return fallback
        candidates = [
            item.name for item in expected.parent.glob("*.md")
            if item != docs / "layout.md" and not item.is_symlink() and item.is_file()
        ]
    except (OSError, RuntimeError):
        # An unreadable folder should not mask the original path error.
        return fallback
    matches = difflib.get_close_matches(expected.name, candidates, n=2, cutoff=0.8)
    if len(matches) != 1:
        return fallback
    suggestion = Path(path).with_name(matches[0]).as_posix()
    return f"{message} Did you mean {suggestion!r}? Update the path or create {location}."


def page_source_path(root: Path, page: Page) -> Path:
    """Return the only allowed source location for a configured page."""
    candidate = root / "README.md" if page.source == "root" else root / "docs" / page.path
    resolved_root = root.resolve()
    try:
        resolved = candidate.resolve()
    except (OSError, RuntimeError) as error:
        raise DocSproutError(f"Unsafe documentation source {candidate}") from error
    if not resolved.is_relative_to(resolved_root):
        raise DocSproutError(f"Unsafe documentation source outside the repository root: {candidate}")
    return resolved


def page_source_reference(page: Page) -> str:
    """Return the repository-relative path used for safe Markdown linking."""
    return "README.md" if page.source == "root" else f"docs/{page.path}"


def require_page_file(root: Path, page: Page, location: str) -> None:
    """Use the same containment checks and repair hints for both layout formats."""
    if not page_source_path(root, page).is_file():
        message = _missing_page_message(root / "docs", page.path, page.section, root_readme=page.source == "root")
        raise DocSproutError(f"{location}: {message}")
