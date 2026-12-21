"""The public `docsprout` command-line interface."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
import shutil
import sys
import tempfile

from .build import build_site
from .audit import audit_project, format_json as format_audit_json, format_text as format_audit_text
from .archive import write_offline_archive
from .report import write_report
from . import __version__
from .config import CONFIG_FILENAME, LEGACY_CONFIG_FILENAME, load_config, resolve_config_path
from .discovery import discover_repository, initial_navigation
from .errors import DocSproutError
from .github_pages import (
    CANONICAL_WORKFLOW_RELATIVE_PATH,
    LEGACY_WORKFLOW_RELATIVE_PATH,
    inspect_workflow,
    render_workflow,
)
from .preview import serve
from .versions import build_all, check_release, load_manifest


def _root_argument(parser: argparse.ArgumentParser) -> None:
    parser.add_argument("--root", type=Path, default=Path.cwd(), help="Project root (default: current directory)")


def _initial_layout_text(home: dict, navigation: list[dict[str, object]]) -> str:
    """Keep generated navigation easy to scan as the page list grows."""
    lines = [
        "{",
        '  "schema_version": 1,',
        '  "unlisted": "exclude",',
        f'  "home": {json.dumps(home)},',
        '  "navigation": [',
    ]
    for section_index, section in enumerate(navigation):
        lines.extend((
            "    {",
            f'      "title": {json.dumps(section["title"])},',
            '      "pages": [',
        ))
        pages = section["pages"]
        for page_index, page in enumerate(pages):
            comma = "," if page_index < len(pages) - 1 else ""
            lines.append(f"        {json.dumps(page)}{comma}")
        comma = "," if section_index < len(navigation) - 1 else ""
        lines.extend(("      ]", f"    }}{comma}"))
    lines.extend(("  ]", "}"))
    return "\n".join(lines) + "\n"


def _init(root: Path) -> list[str]:
    docs = root / "docs"
    resolve_config_path(docs)
    discovery = discover_repository(root)
    docs.mkdir(parents=True, exist_ok=True)
    created: list[str] = []
    if not discovery.has_config:
        project = {"name": discovery.project_name, "description": f"Documentation for {discovery.project_name}"}
        if discovery.github_remote_url:
            project["repository_url"] = discovery.github_remote_url
        (docs / CONFIG_FILENAME).write_text(json.dumps({
            "schema_version": 1, "project": project,
            "theme": {"accent": "#0f766e", "accent_secondary": "#0891b2"},
        }, indent=2) + "\n", encoding="utf-8")
        created.append(f"docs/{CONFIG_FILENAME}")
    navigation = initial_navigation(discovery)
    if not navigation:
        index = docs / "index.md"
        if not index.exists():
            index.write_text(f"# {discovery.project_name}\n\nWelcome to the documentation.\n", encoding="utf-8")
            created.append("docs/index.md")
        navigation = [{"title": "Getting started", "pages": [{"title": "Introduction", "path": "index.md"}]}]
    if not discovery.has_layout:
        pages = [page for section in navigation for page in section["pages"]]
        home = next((page for page in pages if page.get("source") == "root"), None)
        if home is None:
            home = next((page for page in pages if page["path"] == "index.md"), pages[0])
        home_entry = {key: home[key] for key in ("path", "source") if key in home}
        (docs / "layout.json").write_text(_initial_layout_text(home_entry, navigation), encoding="utf-8")
        created.append("docs/layout.json")
    detected = ["Git repository" if discovery.is_git_repository else "non-Git project"]
    if discovery.github_remote_url:
        detected.append(f"GitHub remote {discovery.github_remote_url}")
    if discovery.has_readme:
        detected.append("root README.md")
    if discovery.documents:
        detected.append(f"{len(discovery.documents)} Markdown document(s) under docs/")
    if discovery.has_config or discovery.has_layout:
        detected.append("existing configuration")
    messages = [f"Initialised {docs}", f"Detected: {', '.join(detected)}."]
    if created:
        messages.append(f"Created: {', '.join(created)}.")
    else:
        messages.append("Existing configuration was left authoritative; no files were changed.")
    if discovery.has_layout:
        messages.append("Existing layout controls published pages.")
    else:
        messages.append("Published automatically: README.md and Markdown under docs/ only.")
    if discovery.ancillary_documents:
        messages.append(f"Available for explicit inclusion: {', '.join(discovery.ancillary_documents)}.")
    messages.append("Existing Markdown was left untouched.")
    if not discovery.has_layout and navigation:
        sections = ", ".join(
            f"{section['title']} ({len(section['pages'])} page{'s' if len(section['pages']) != 1 else ''})"
            for section in navigation
        )
        messages.append(f"Navigation sections: {sections}.")
    config_filename = LEGACY_CONFIG_FILENAME if discovery.has_legacy_dockit_config else CONFIG_FILENAME
    layout_filename = "layout.md" if (docs / "layout.md").is_file() else "layout.json"
    messages.extend((
        "DocSprout is ready.",
        "  Write documentation: README.md and docs/*.md",
        f"  Add, rename, group or reorder pages:  docs/{layout_filename}",
        f"  Change colours, logo and presentation:  docs/{config_filename}",
        "  Preview:  docsprout serve",
    ))
    if discovery.has_legacy_dockit_config:
        messages.append(
            f"  Migration:  rename docs/{LEGACY_CONFIG_FILENAME} to docs/{CONFIG_FILENAME}; "
            "the legacy name is removed in v2.0.0."
        )
    return messages


def _check(root: Path):
    with tempfile.TemporaryDirectory(prefix="docsprout-check-") as temporary:
        result = build_site(root=root, output=Path(temporary) / "site", release="preview")
    return result


def _github_pages(root: Path, *, update: bool) -> list[str]:
    """Prepare only DocSprout-owned configuration and its Pages caller workflow."""
    discovery = discover_repository(root)
    if not discovery.is_git_repository:
        raise DocSproutError(
            "github-pages: this folder is not a Git repository. Run the command from a repository you plan to push to GitHub."
        )
    version = f"v{__version__}"
    canonical_path = root / CANONICAL_WORKFLOW_RELATIVE_PATH
    legacy_path = root / LEGACY_WORKFLOW_RELATIVE_PATH
    canonical = inspect_workflow(canonical_path, version)
    legacy = inspect_workflow(legacy_path, version)
    for inspection in (canonical, legacy):
        if inspection.state == "unsafe":
            raise DocSproutError(
                f"{inspection.path} contains a symlinked path component. Use a regular repository-local path; no files were changed."
            )
    if canonical.state != "absent" and legacy.state != "absent":
        raise DocSproutError(
            f"Both {CANONICAL_WORKFLOW_RELATIVE_PATH} and {LEGACY_WORKFLOW_RELATIVE_PATH} exist. "
            "DocSprout will not create a second deployment workflow: keep the canonical "
            f"{CANONICAL_WORKFLOW_RELATIVE_PATH} and remove {LEGACY_WORKFLOW_RELATIVE_PATH}."
        )
    if canonical.state == "unmanaged":
        raise DocSproutError(
            f"{CANONICAL_WORKFLOW_RELATIVE_PATH} already exists and is not managed by DocSprout. No files were changed."
        )
    if canonical.state == "malformed":
        raise DocSproutError(
            f"{CANONICAL_WORKFLOW_RELATIVE_PATH} is marked as DocSprout-managed but is malformed. Repair it manually; no files were changed."
        )
    if legacy.state == "unmanaged":
        raise DocSproutError(
            f"{LEGACY_WORKFLOW_RELATIVE_PATH} already exists and is not managed by DocSprout. "
            f"DocSprout will not overwrite it or create {CANONICAL_WORKFLOW_RELATIVE_PATH} alongside it. "
            "Remove or rename it first; no files were changed."
        )
    if legacy.state == "malformed":
        raise DocSproutError(
            f"{LEGACY_WORKFLOW_RELATIVE_PATH} is marked as DocSprout-managed but is malformed. Repair it manually; no files were changed."
        )
    if canonical.state != "absent":
        workflow, inspection = canonical_path, canonical
    elif legacy.state != "absent":
        workflow, inspection = legacy_path, legacy
    else:
        workflow, inspection = canonical_path, canonical
    relative_workflow = workflow.relative_to(root).as_posix()
    if update:
        if inspection.state == "absent":
            raise DocSproutError(f"{CANONICAL_WORKFLOW_RELATIVE_PATH} does not exist. Run 'docsprout github-pages' first.")
        if inspection.state == "current":
            return ["GitHub Pages workflow is already current. No changes required."]
        workflow.write_text(render_workflow(version), encoding="utf-8")
        messages = [f"Updated {relative_workflow} from {inspection.version} to {version}."]
        if workflow == legacy_path:
            messages.append(f"Kept the existing managed path; new projects use {CANONICAL_WORKFLOW_RELATIVE_PATH}.")
        return messages
    if inspection.state == "outdated":
        return [
            f"{relative_workflow} is managed by DocSprout but uses {inspection.version}; current DocSprout is {version}.",
            "Run 'docsprout github-pages --update' to update only that workflow.",
        ]
    if discovery.has_config or discovery.has_layout:
        try:
            load_config(root)
        except DocSproutError as error:
            raise DocSproutError(f"github-pages: existing DocSprout configuration is invalid: {error}. No files were changed.") from error
    initialisation = _init(root)
    result = _check(root)
    if inspection.state == "absent":
        workflow.parent.mkdir(parents=True, exist_ok=True)
        workflow.write_text(render_workflow(version), encoding="utf-8")
    created = next((message for message in initialisation if message.startswith("Created:")), None)
    messages = ["DocSprout is ready for GitHub Pages."]
    if created:
        messages.extend((created, f"Created: {relative_workflow}."))
    else:
        messages.append("No changes required.")
    home = result.home_document
    if result.home_source == "docs" and home == "README.md":
        home = f"docs/{home}"
    messages.append(f"Home: {home}")
    if discovery.github_remote_url:
        messages.append(f"GitHub remote: {discovery.github_remote_url}")
    else:
        messages.append("GitHub remote: not connected to GitHub yet; add a remote before pushing.")
    messages.extend(("Next:", "  git add .", '  git commit -m "Add DocSprout documentation"', "  git push"))
    return messages


def _doctor(root: Path) -> list[str]:
    messages = [f"Project root: {root}"]
    if not (root / "docs").is_dir():
        return [*messages, "ERROR: docs directory is missing"]
    try:
        config = load_config(root)
        messages.append(f"Documentation: {'legacy discovery' if config.legacy else 'modern configuration'} ({len(config.pages)} page(s))")
        if config.config_filename == LEGACY_CONFIG_FILENAME:
            messages.append(
                f"WARNING: docs/{LEGACY_CONFIG_FILENAME} uses the legacy configuration name; "
                f"rename it to docs/{CONFIG_FILENAME} (the legacy name is removed in v2.0.0)"
            )
        if config.palette:
            messages.append(f"Theme: accent {config.palette.accent} verified against every shipped reading surface")
            if config.palette.secondary_derived:
                messages.append(f"Theme: accent_secondary derived as {config.palette.accent_secondary} from theme.accent")
            if config.palette.note:
                messages.append(f"WARNING: {config.palette.note}")
    except DocSproutError as error:
        messages.append(f"ERROR: {error}")
    if (root / "docs" / "versions.json").exists():
        try:
            manifest = load_manifest(root)
            messages.append(f"Versions: {len(manifest.versions)} declared; current {manifest.current}")
            messages.append("Status: versioned release configured")
            if shutil.which("git") is None:
                messages.append("ERROR: Git is required for build-all")
            else:
                try:
                    check_release(root)
                    current = next(entry for entry in manifest.versions if entry.release == manifest.current)
                    messages.append(f"Release refs: verified; current {current.source_ref} matches HEAD")
                    messages.append("Next: follow the pre-publish checklist before publishing.")
                except DocSproutError as error:
                    messages.append(f"ERROR: Release refs: {error}")
        except DocSproutError as error:
            messages.append(f"ERROR: {error}")
    else:
        messages.append("Versions: no versions.json (single-release preview only)")
        messages.append("Status: preview-ready")
        messages.append("Next: run docsprout serve.")
    canonical_workflow = inspect_workflow(root / CANONICAL_WORKFLOW_RELATIVE_PATH, f"v{__version__}")
    if canonical_workflow.state != "absent":
        managed, workflow_path = canonical_workflow, CANONICAL_WORKFLOW_RELATIVE_PATH
    else:
        managed, workflow_path = inspect_workflow(root / LEGACY_WORKFLOW_RELATIVE_PATH, f"v{__version__}"), LEGACY_WORKFLOW_RELATIVE_PATH
    if managed.state == "current":
        messages.append(f"GitHub Pages workflow: configured; DocSprout version: {managed.version}")
        if workflow_path == LEGACY_WORKFLOW_RELATIVE_PATH:
            messages.append(
                f"Note: {workflow_path} is the pre-rebrand managed path; new projects use {CANONICAL_WORKFLOW_RELATIVE_PATH}."
            )
    elif managed.state == "outdated":
        messages.append(f"GitHub Pages workflow: update available ({managed.version} → v{__version__}); run docsprout github-pages --update")
    elif managed.state == "unmanaged":
        messages.append(f"WARNING: {workflow_path} is not managed by DocSprout")
    elif managed.state == "malformed":
        messages.append(f"WARNING: {workflow_path} is marked DocSprout-managed but malformed")
    elif managed.state == "unsafe":
        messages.append(f"WARNING: {workflow_path} contains a symlinked path component")
    else:
        workflows = sorted((root / ".github" / "workflows").glob("*.y*ml"))
        workflow_text = "\n".join(path.read_text(encoding="utf-8", errors="replace") for path in workflows)
        if "publish-docs.yml@" in workflow_text or "./.github/workflows/publish-docs.yml" in workflow_text:
            mode = "single-version" if "versioned: false" in workflow_text else "historical"
            messages.append(f"Pages: DocSprout {mode} workflow detected")
            if "publish-docs.yml@main" in workflow_text:
                messages.append("WARNING: Pages workflow uses moving ref @main; pin a released DocSprout tag.")
        else:
            messages.append("Pages: no DocSprout workflow detected; see the GitHub Pages guide.")
    return messages


def main(argv: list[str] | None = None, *, prog: str = "docsprout") -> int:
    parser = argparse.ArgumentParser(prog=prog, description="Build offline-friendly Markdown documentation sites for code projects.")
    parser.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    commands = parser.add_subparsers(dest="command", required=True)
    for name, help_text in (("build", "build current documentation"), ("build-all", "build every immutable release"), ("check", "validate documentation"), ("audit", "report publication-readiness diagnostics"), ("check-release", "validate release refs"), ("init", "adopt or create documentation safely"), ("serve", "validate, build, and preview documentation locally"), ("github-pages", "prepare safe GitHub Pages deployment"), ("doctor", "diagnose project setup")):
        command = commands.add_parser(name, help=help_text)
        _root_argument(command)
        if name == "build":
            command.add_argument("--output", type=Path, help="Output directory (default: build/docs-site)")
            command.add_argument("--release", help="Display release (default: manifest current or preview)")
            command.add_argument("--manual", action="store_true", help="Also create a printable manual.html")
            command.add_argument("--offline-archive", type=Path, help="Also write a deterministic offline ZIP")
        if name == "build-all":
            command.add_argument("--output", type=Path, help="Output directory (default: build/docs-site)")
        if name == "serve":
            command.add_argument("--host", default="127.0.0.1", help="Host interface (default: 127.0.0.1)")
            command.add_argument("--port", type=int, default=8000, help="Port number (default: 8000)")
        if name == "github-pages":
            command.add_argument("--update", action="store_true", help="Update only a recognised managed Pages workflow")
        if name == "audit":
            command.add_argument("--report", action="store_true", help="Write the local dashboard to build/audit.html")
            command.add_argument("--writing", action="store_true", help="Suggest clearer links, image descriptions and section breaks")
            command.add_argument("--strict", action="store_true", help="Treat warnings as a failing audit")
            command.add_argument("--format", choices=("text", "json"), default="text", help="Output format (default: text)")
    args = parser.parse_args(argv)
    root = args.root.resolve()
    try:
        if args.command == "init":
            print("\n".join(_init(root)))
        elif args.command == "build":
            release = args.release
            if release is None and (root / "docs" / "versions.json").exists():
                release = load_manifest(root).current
            output = args.output or root / "build" / "docs-site"
            result = build_site(root=root, output=output, release=release or "preview", manual=args.manual)
            if args.offline_archive:
                write_offline_archive(output, args.offline_archive, release or "preview")
            print(f"Built {result.page_count} page(s) in {output}")
        elif args.command == "build-all":
            output = args.output or root / "build" / "docs-site"
            result = build_all(root=root, output=output)
            print(f"Built {result.release_count} release(s), {result.page_count} page(s) total")
        elif args.command == "check":
            result = _check(root)
            excluded = f"; {result.excluded_count} unlisted document(s) excluded" if result.excluded_count else ""
            print(f"Documentation check passed: {result.section_count} section(s), {result.page_count} page(s){excluded}")
            if result.palette_note:
                print(f"Note: {result.palette_note}")
        elif args.command == "audit":
            result = audit_project(root, writing=args.writing)
            if args.report:
                report = write_report(root, result, writing=args.writing, strict=args.strict)
                if args.format == "text":
                    print(f"Report: {report}")
            print(format_audit_json(result) if args.format == "json" else format_audit_text(result))
            return 1 if result.errors or (args.strict and result.warnings) else 0
        elif args.command == "serve":
            if not 1 <= args.port <= 65535:
                raise DocSproutError("serve: port must be between 1 and 65535")
            _check(root)
            serve(root, args.host, args.port)
        elif args.command == "github-pages":
            print("\n".join(_github_pages(root, update=args.update)))
        elif args.command == "check-release":
            manifest = check_release(root)
            print(f"Release check passed: {len(manifest.versions)} immutable release(s)")
        else:
            messages = _doctor(root)
            print("\n".join(messages))
            return 1 if any(message.startswith("ERROR:") for message in messages) else 0
    except (DocSproutError, PermissionError) as error:
        print(f"{prog}: {error}")
        return 2 if args.command == "audit" else 1
    return 0


def main_dockit_fp() -> int:
    """Console-script entry point for the deprecated ``dockit-fp`` alias."""
    print("dockit-fp: deprecated command; use 'docsprout' instead.", file=sys.stderr)
    return main(prog="dockit-fp")
