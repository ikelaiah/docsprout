"""Local preview server. Only HTTP responses carry the live preview client."""

from __future__ import annotations

from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
import importlib
from io import BytesIO
import json
import re
from pathlib import Path
import threading
from urllib.parse import urlsplit
from uuid import uuid4

from . import build as build_module
from .markdown import HEADING
from .versions import load_manifest


# Rendering modules the preview watches and reloads, in dependency order.
# errors and models are deliberately absent: their exception and dataclass
# identities are shared across modules and must never be reloaded mid-flight.
RENDERER_MODULES = ("assets", "palette", "highlight", "documents", "layout_markdown", "config", "markdown", "build")


def _navigation_entry(docs: Path, path: str, markdown: bool) -> str | None:
    """Read only the start of an unpublished file, without following it outside docs."""
    source = docs / path
    try:
        if not source.resolve().is_relative_to(docs.resolve()) or len(path.splitlines()) != 1:
            return None
        with source.open(encoding="utf-8-sig") as stream:
            lines = stream.read(4096).splitlines()
    except (OSError, UnicodeError, RuntimeError):
        # Ignore an inaccessible draft without interrupting the published site.
        return None
    title = source.stem.replace("-", " ").replace("_", " ").strip() or path
    for line in lines:
        heading = HEADING.match(line)
        if heading and heading[1] == "#" and heading[2].strip():
            title = heading[2].strip()
            break
    if markdown:
        label = re.sub(r"([\\\[\]])", r"\\\1", title)
        target = re.sub(r"([\\()])", r"\\\1", path)
        return f"- [{label}]({target})"
    return json.dumps({"title": title, "path": path}, ensure_ascii=False)


class _PreviewBuilder:
    """Rebuild a local preview when its documentation sources change."""

    def __init__(
        self, *, root: Path, output: Path, release: str, local: bool = True,
        renderer_sources: tuple[Path, ...] | None = None,
    ) -> None:
        self.root = root.resolve()
        self.output = output.resolve()
        self.release = release
        self._local = local
        self._suggestions: dict[str, dict[str, str]] = {}
        self._snapshot: tuple[tuple[str, int, int], ...] = ()
        self._asset_sources: tuple[Path, ...] = ()
        package = Path(__file__).resolve().parent
        self._renderer_sources = tuple(
            path.resolve()
            for path in (
                renderer_sources
                if renderer_sources is not None
                else tuple(package / f"{name}.py" for name in RENDERER_MODULES)
            )
        )
        self._renderer_snapshot: tuple[tuple[str, int, int], ...] = ()
        self._lock = threading.Lock()
        self._last_failure: str | None = None
        self._revision = ""
        self._client = Path(__file__).with_name("preview.html").read_bytes()

    def poll(self) -> None:
        """Rebuild when sources changed and report the outcome once.

        A failed build is retried on every poll (it may be a transient file
        lock), but an unchanged failure is printed only the first time.
        """
        with self._lock:
            try:
                rebuilt = self.rebuild_if_changed()
            except Exception as error:
                message = str(error) or type(error).__name__
                if message != self._last_failure:
                    self._last_failure = message
                    print(f"Preview rebuild failed: {message}")
                    print("Still serving the last successful preview; retrying automatically.")
                return
            self._last_failure = None
            if rebuilt:
                print("Rebuilt documentation preview.")

    def status(self) -> bytes:
        with self._lock:
            return json.dumps({
                "revision": self._revision,
                "error": self._last_failure,
                "suggestions": list(self._suggestions.values()),
            }).encode()

    def render_page(self, path: Path) -> bytes | None:
        # Read the page and its revision together, even when a save arrives
        # between the browser's navigation and its first status request.
        with self._lock:
            try:
                page = path.read_bytes()
            except OSError:
                return None
            if b'<main class="prose" id="content"' not in page:
                return None
            client = self._client.replace(b"{{revision}}", self._revision.encode())
            return page.replace(b"</body></html>", client + b"</body></html>", 1)

    @staticmethod
    def _stamp(path: Path) -> tuple[int, int]:
        info = path.stat()
        return (info.st_mtime_ns, info.st_size)

    def _source_snapshot(self) -> tuple[tuple[str, int, int], ...]:
        sources = [path for path in self._asset_sources if path.is_file()]
        readme = self.root / "README.md"
        if readme.is_file():
            sources.append(readme)
        docs = self.root / "docs"
        if docs.is_dir():
            sources.extend(path for path in docs.rglob("*") if path.is_file())
        return tuple(
            (path.relative_to(self.root).as_posix(), *self._stamp(path))
            for path in sorted(set(sources))
        )

    def _renderer_source_snapshot(self) -> tuple[tuple[str, int, int], ...]:
        return tuple(
            (path.as_posix(), *self._stamp(path))
            for path in self._renderer_sources if path.is_file()
        )

    @staticmethod
    def _reload_renderer() -> None:
        for name in RENDERER_MODULES:
            importlib.reload(importlib.import_module(f"docsprout.{name}"))

    def _suggest_new_pages(self, excluded: tuple[str, ...]) -> None:
        previous = {path for path, _, _ in self._snapshot}
        docs = self.root / "docs"
        markdown = (docs / "layout.md").is_file()
        suggestions = {}
        for path in excluded:
            pending = self._suggestions.get(path)
            if not pending and f"docs/{path}" in previous:
                continue
            entry = _navigation_entry(docs, path, markdown)
            if entry:
                suggestions[path] = {
                    "id": pending["id"] if pending else uuid4().hex,
                    "layout": "docs/layout.md" if markdown else "docs/layout.json",
                    "entry": entry,
                }
        self._suggestions = suggestions

    def _build(self) -> None:
        # Resolve configured dependencies only when building, not on each poll.
        # Read through the renderer module so live reload uses current code.
        config = build_module.load_config(self.root)
        self._asset_sources = tuple(
            self.root / path for path in (config.banner, config.logo, config.custom_css) if path
        )
        # Snapshot before building: a source saved while the build runs must
        # stay dirty so the next poll rebuilds it instead of serving it stale.
        source_snapshot = self._source_snapshot()
        renderer_snapshot = self._renderer_source_snapshot()
        build_module.build_site(root=self.root, output=self.output, release=self.release)
        if self._local and self._revision:
            self._suggest_new_pages(config.excluded_documents)
        self._snapshot = source_snapshot
        self._renderer_snapshot = renderer_snapshot
        self._revision = uuid4().hex

    def build_initial(self) -> None:
        with self._lock:
            self._build()

    def rebuild_if_changed(self) -> bool:
        changed = self._source_snapshot() != self._snapshot
        renderer_changed = self._renderer_source_snapshot() != self._renderer_snapshot
        if not changed and not renderer_changed:
            return False
        if renderer_changed:
            self._reload_renderer()
        self._build()
        return True


class _PreviewRequestHandler(SimpleHTTPRequestHandler):
    """Serve a preview without allowing a browser cache to hide rebuilds."""

    def __init__(self, *args, preview: _PreviewBuilder, **kwargs) -> None:
        self._preview = preview
        super().__init__(*args, **kwargs)

    def send_head(self):
        route = urlsplit(self.path).path
        if route == "/.docsprout-preview":
            # Status checks neither rescan the source tree nor fill the log.
            body = self._preview.status()
            self.send_response_only(200)
            self.send_header("Content-Type", "application/json")
        else:
            self._preview.poll()
            path = Path(self.translate_path(self.path))
            if route.endswith("/"):
                path = path / "index.html"
            if path.suffix != ".html":
                return super().send_head()
            body = self._preview.render_page(path)
            if body is None:
                return super().send_head()
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        return BytesIO(body)

    def end_headers(self) -> None:
        self.send_header("Cache-Control", "no-store, max-age=0")
        super().end_headers()


def _watch_preview(preview: _PreviewBuilder, stopped: threading.Event) -> None:
    # poll() keeps the thread alive through transient source errors (editor
    # atomic saves, antivirus locks); the next poll retries.
    while not stopped.wait(0.25):
        preview.poll()


def serve(root: Path, host: str, port: int) -> None:
    """Build and serve the validated project while watching for edits."""
    output = root / "build" / "docs-site"
    release = load_manifest(root).current if (root / "docs" / "versions.json").exists() else "preview"
    preview = _PreviewBuilder(root=root, output=output, release=release, local=host in {"127.0.0.1", "localhost"})
    preview.build_initial()
    handler = partial(_PreviewRequestHandler, directory=str(output), preview=preview)
    server = ThreadingHTTPServer((host, port), handler)
    stopped = threading.Event()
    watcher = threading.Thread(target=_watch_preview, args=(preview, stopped), daemon=True)
    watcher.start()
    print(f"Serving documentation at http://{host}:{port}/")
    print("Watching documentation files for changes.")
    print("Press Ctrl+C to stop.")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("Stopped documentation server.")
    finally:
        stopped.set()
        watcher.join(timeout=1)
        server.server_close()
