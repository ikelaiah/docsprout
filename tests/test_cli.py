import io
from contextlib import redirect_stdout
import json
from pathlib import Path
import subprocess
import tempfile
import threading
import time
import unittest
from unittest.mock import patch

from docsprout import build as build_module
from docsprout.cli import main
from docsprout.preview import _PreviewBuilder, _watch_preview
from docsprout.errors import DocSproutError


class CliTests(unittest.TestCase):
    def test_check_and_audit_locate_the_opening_line_of_invalid_markdown(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            with redirect_stdout(io.StringIO()):
                self.assertEqual(0, main(["init", "--root", str(root)]))
            for invalid, reason in (
                ("- Try this\n  ```bash\n  echo hello", "unclosed fenced code block"),
                ("Formula\n$$\nx", "unclosed display math block"),
                ("\n> [!TYPO] Hello", "unsupported admonition"),
            ):
                (root / "docs" / "index.md").write_text("# Guide\n\n" + invalid, encoding="utf-8")
                for command, status in (("check", 1), ("audit", 2)):
                    with self.subTest(command=command, reason=reason):
                        output = io.StringIO()
                        with redirect_stdout(output):
                            self.assertEqual(status, main([command, "--root", str(root)]))
                        self.assertIn("docs/index.md:4:", output.getvalue())
                        self.assertIn(reason, output.getvalue())

    def test_check_reports_the_root_readme_for_its_broken_link(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            (root / "README.md").write_text("# Home\n\n[Guide](docs/missing.md)", encoding="utf-8")
            output = io.StringIO()
            with redirect_stdout(output):
                self.assertEqual(0, main(["init", "--root", str(root)]))
                self.assertEqual(1, main(["check", "--root", str(root)]))
            self.assertIn("docsprout: README.md: linked Markdown page", output.getvalue())

    def test_build_reports_a_locked_output_directory(self) -> None:
        error = PermissionError(13, "Permission denied", "build/docs-site")
        with patch("docsprout.cli.build_site", side_effect=error), redirect_stdout(io.StringIO()) as output:
            self.assertEqual(1, main(["build", "--release", "preview"]))
        self.assertIn("Permission denied", output.getvalue())
        self.assertIn("build/docs-site", output.getvalue())

    def _git(self, root: Path, *arguments: str) -> None:
        subprocess.run(["git", *arguments], cwd=root, check=True, capture_output=True, text=True)

    def test_init_creates_a_non_destructive_minimal_project(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            output = io.StringIO()

            with redirect_stdout(output):
                self.assertEqual(0, main(["init", "--root", str(root)]))
            self.assertTrue((root / "docs" / "docsprout.json").exists())
            layout = json.loads((root / "docs" / "layout.json").read_text(encoding="utf-8"))
            self.assertEqual({"path": "index.md"}, layout["home"])
            self.assertEqual("exclude", layout["unlisted"])
            self.assertIn("DocSprout is ready.", output.getvalue())
            self.assertIn("docs/layout.json", output.getvalue())
            self.assertIn("docs/docsprout.json", output.getvalue())
            self.assertIn("Preview:  docsprout serve", output.getvalue())
            self.assertIn("Navigation sections: Getting started (1 page).", output.getvalue())
            self.assertEqual(0, main(["init", "--root", str(root)]))

    def test_init_adopts_a_readme_and_nested_docs_without_publishing_ancillary_files(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            docs = root / "docs"
            (docs / "getting-started").mkdir(parents=True)
            readme = root / "README.md"
            readme.write_text("# Existing project", encoding="utf-8")
            (docs / "getting-started" / "quick-start.md").write_text("# Quick start", encoding="utf-8")
            (docs / "reference.md").write_text("# API", encoding="utf-8")
            changelog = root / "CHANGELOG.md"
            changelog.write_text("# Changes", encoding="utf-8")
            contributing = root / "CONTRIBUTING.md"
            contributing.write_text("# Contributing", encoding="utf-8")
            before = {path: path.read_text(encoding="utf-8") for path in (readme, changelog, contributing, docs / "getting-started" / "quick-start.md", docs / "reference.md")}
            output = io.StringIO()

            with redirect_stdout(output):
                self.assertEqual(0, main(["init", "--root", str(root)]))

            layout = json.loads((docs / "layout.json").read_text(encoding="utf-8"))
            self.assertEqual("exclude", layout["unlisted"])
            layout_text = (docs / "layout.json").read_text(encoding="utf-8")
            self.assertIn('        {"title": "Quick Start", "path": "getting-started/quick-start.md"}', layout_text)
            pages = [page for section in layout["navigation"] for page in section["pages"]]
            self.assertEqual(
                [
                    {"title": "Overview", "path": "README.md", "source": "root"},
                    {"title": "Quick Start", "path": "getting-started/quick-start.md"},
                    {"title": "Reference", "path": "reference.md"},
                ],
                pages,
            )
            self.assertIn("Available for explicit inclusion: CHANGELOG.md, CONTRIBUTING.md", output.getvalue())
            self.assertEqual(before, {path: path.read_text(encoding="utf-8") for path in before})

    def test_init_publishes_root_and_docs_readmes_as_distinct_pages(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            docs = root / "docs"
            docs.mkdir()
            (root / "README.md").write_text("# Project overview\n\n[Docs](docs/README.md)", encoding="utf-8")
            (docs / "README.md").write_text("# Documentation home\n\n[Project](../README.md)", encoding="utf-8")

            self.assertEqual(0, main(["init", "--root", str(root)]))
            self.assertEqual(0, main(["check", "--root", str(root)]))
            audit = io.StringIO()
            with redirect_stdout(audit):
                self.assertEqual(0, main(["audit", "--root", str(root)]))
            self.assertIn("Ready to publish.", audit.getvalue())
            self.assertEqual(0, main(["build", "--root", str(root), "--output", str(root / "site")]))

            layout = json.loads((docs / "layout.json").read_text(encoding="utf-8"))
            pages = [page for section in layout["navigation"] for page in section["pages"]]
            self.assertEqual(("README.md", "root"), (layout["home"]["path"], layout["home"]["source"]))
            self.assertEqual([("README.md", "root"), ("README.md", "docs")], [
                (page["path"], page.get("source", "docs")) for page in pages
            ])
            project_page = (root / "site" / "index.html").read_text(encoding="utf-8")
            docs_page = (root / "site" / "docs" / "README.html").read_text(encoding="utf-8")
            self.assertIn("Project overview", project_page)
            self.assertIn("Documentation home", docs_page)
            self.assertIn('href="docs/README.html"', project_page)
            self.assertIn('href="../index.html"', docs_page)

    def test_init_uses_github_remote_metadata_and_leaves_an_existing_layout_authoritative(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            self._git(root, "init")
            self._git(root, "remote", "add", "origin", "git@github.com:example/existing-project.git")
            docs = root / "docs"
            docs.mkdir()
            (root / "README.md").write_text("# Existing", encoding="utf-8")
            (docs / "index.md").write_text("# Documentation", encoding="utf-8")
            (docs / "layout.json").write_text(
                '{"schema_version": 1, "navigation": [{"title": "Docs", "pages": [{"title": "Home", "path": "index.md"}]}]}\n',
                encoding="utf-8",
            )
            output = io.StringIO()
            with redirect_stdout(output):
                self.assertEqual(0, main(["init", "--root", str(root)]))
            config = json.loads((docs / "docsprout.json").read_text(encoding="utf-8"))
            self.assertEqual("existing-project", config["project"]["name"])
            self.assertEqual("https://github.com/example/existing-project", config["project"]["repository_url"])

            layout_before = (docs / "layout.json").read_text(encoding="utf-8")
            (docs / "new.md").write_text("# New", encoding="utf-8")
            with redirect_stdout(io.StringIO()):
                self.assertEqual(0, main(["init", "--root", str(root)]))
            self.assertEqual(layout_before, (docs / "layout.json").read_text(encoding="utf-8"))
            self.assertIn("Existing layout controls published pages.", output.getvalue())
            self.assertNotIn("Published automatically:", output.getvalue())

    def test_init_keeps_an_existing_docs_index_and_excludes_arbitrary_root_markdown(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            docs = root / "docs"
            docs.mkdir()
            (docs / "index.md").write_text("# Existing docs home", encoding="utf-8")
            notes = root / "NOTES.md"
            notes.write_text("# Private notes", encoding="utf-8")

            self.assertEqual(0, main(["init", "--root", str(root)]))

            layout = json.loads((docs / "layout.json").read_text(encoding="utf-8"))
            paths = [page["path"] for section in layout["navigation"] for page in section["pages"]]
            self.assertEqual(["index.md"], paths)
            self.assertEqual("# Existing docs home", (docs / "index.md").read_text(encoding="utf-8"))
            self.assertNotIn("NOTES.md", paths)

    def test_serve_validates_then_serves_on_the_requested_host_and_port(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            self.assertEqual(0, main(["init", "--root", str(root)]))
            events: list[tuple[str, object]] = []

            class Server:
                def serve_forever(self) -> None:
                    events.append(("serve", None))

                def server_close(self) -> None:
                    events.append(("close", None))

            def make_server(address, handler):
                events.append(("address", address))
                return Server()

            output = io.StringIO()
            with patch("docsprout.preview.ThreadingHTTPServer", side_effect=make_server):
                with redirect_stdout(output):
                    self.assertEqual(0, main(["serve", "--root", str(root), "--host", "127.0.0.1", "--port", "8000"]))

            self.assertEqual(("address", ("127.0.0.1", 8000)), events[0])
            self.assertEqual(["serve", "close"], [event[0] for event in events[1:]])
            self.assertIn("Serving documentation at http://127.0.0.1:8000/", output.getvalue())

    def test_preview_rebuilds_when_documentation_changes(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            self.assertEqual(0, main(["init", "--root", str(root)]))
            preview = _PreviewBuilder(root=root, output=root / "build" / "docs-site", release="preview")
            preview.build_initial()

            (root / "docs" / "index.md").write_text("# Updated preview\n\nThe rebuilt page is current.", encoding="utf-8")

            self.assertTrue(preview.rebuild_if_changed())
            self.assertIn("Updated preview", (root / "build" / "docs-site" / "index.html").read_text(encoding="utf-8"))
            self.assertFalse(preview.rebuild_if_changed())

    def test_preview_rebuilds_when_renderer_source_changes(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            self.assertEqual(0, main(["init", "--root", str(root)]))
            renderer = root / "renderer.py"
            renderer.write_text("first renderer", encoding="utf-8")
            preview = _PreviewBuilder(
                root=root,
                output=root / "build" / "docs-site",
                release="preview",
                renderer_sources=(renderer,),
            )
            preview.build_initial()

            renderer.write_text("updated renderer", encoding="utf-8")

            with patch("docsprout.preview.importlib.reload") as reload:
                self.assertTrue(preview.rebuild_if_changed())
            self.assertTrue(reload.called)

    def test_preview_rebuilds_after_a_source_change_lands_during_the_build(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            self.assertEqual(0, main(["init", "--root", str(root)]))
            preview = _PreviewBuilder(root=root, output=root / "build" / "docs-site", release="preview")
            preview.build_initial()
            (root / "docs" / "index.md").write_text("# First change\n\nContent.", encoding="utf-8")

            original = build_module.build_site
            saved = {"done": False}

            def build_then_save(**kwargs):
                result = original(**kwargs)
                if not saved["done"]:
                    saved["done"] = True
                    (root / "docs" / "index.md").write_text("# Saved mid-build\n\nContent.", encoding="utf-8")
                return result

            with patch.object(build_module, "build_site", new=build_then_save):
                self.assertTrue(preview.rebuild_if_changed())
                self.assertTrue(preview.rebuild_if_changed(), "a save during the build must stay queued")

            built = (root / "build" / "docs-site" / "index.html").read_text(encoding="utf-8")
            self.assertIn("Saved mid-build", built)
            self.assertFalse(preview.rebuild_if_changed())

    def test_preview_retries_a_failed_build_without_another_source_change(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            self.assertEqual(0, main(["init", "--root", str(root)]))
            preview = _PreviewBuilder(root=root, output=root / "build" / "docs-site", release="preview")
            preview.build_initial()
            (root / "docs" / "index.md").write_text("# Updated after retry\n", encoding="utf-8")

            with patch.object(build_module, "build_site", side_effect=OSError("temporary read failure")):
                with self.assertRaisesRegex(OSError, "temporary read failure"):
                    preview.rebuild_if_changed()

            self.assertTrue(preview.rebuild_if_changed())
            self.assertIn("Updated after retry", (root / "build" / "docs-site" / "index.html").read_text(encoding="utf-8"))

    def test_preview_suggests_only_new_unpublished_pages(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            main(["init", "--root", temporary])
            docs = root / "docs"
            (docs / "old.md").write_text("# Private", encoding="utf-8")
            output = root / "build/docs-site"
            preview = _PreviewBuilder(root=root, output=output, release="preview")
            shared = _PreviewBuilder(root=root, output=root / "build/shared", release="preview", local=False)
            preview.build_initial()
            shared.build_initial()
            (docs / "guides").mkdir()
            page = docs / "guides/start.md"
            page.write_text('# Get "started"', encoding="utf-8")
            draft = docs / "draft.md"
            draft.write_text("# Draft", encoding="utf-8")
            preview.poll()
            shared.poll()
            self.assertEqual([], json.loads(shared.status())["suggestions"])
            suggestions = json.loads(preview.status())["suggestions"]
            self.assertEqual(2, len(suggestions))
            entry = json.loads(suggestions[1]["entry"])
            self.assertEqual({"title": 'Get "started"', "path": "guides/start.md"}, entry)
            self.assertNotIn("guides/start.md", (output / "index.html").read_text(encoding="utf-8"))
            self.assertFalse((output / "guides/start.html").exists())
            draft.rename(docs / "later.md")
            layout = docs / "layout.json"
            config = json.loads(layout.read_text(encoding="utf-8"))
            layout.write_text("{", encoding="utf-8")
            preview.poll()
            self.assertTrue(json.loads(preview.status())["error"])
            config["navigation"][0]["pages"].append(entry)
            layout.write_text(json.dumps(config), encoding="utf-8")
            preview.poll()
            self.assertTrue((output / "guides/start.html").exists())
            remaining, = json.loads(preview.status())["suggestions"]
            self.assertEqual("later.md", json.loads(remaining["entry"])["path"])
            (docs / "later.md").unlink()
            preview.poll()
            self.assertEqual([], json.loads(preview.status())["suggestions"])

    def test_preview_reports_an_unchanged_failure_once_and_its_recovery(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            self.assertEqual(0, main(["init", "--root", str(root)]))
            preview = _PreviewBuilder(root=root, output=root / "build" / "docs-site", release="preview")
            preview.build_initial()
            index = root / "docs" / "index.md"
            initial = json.loads(preview.status())
            index.write_text("# Home\n\n```\nunclosed\n", encoding="utf-8")
            output = io.StringIO()
            with redirect_stdout(output):
                for _ in range(4):
                    preview.poll()
            self.assertEqual(1, output.getvalue().count("Preview rebuild failed"))
            self.assertIn("Still serving the last successful preview", output.getvalue())
            failed = json.loads(preview.status())
            self.assertEqual(initial["revision"], failed["revision"])
            self.assertIn("docs/index.md:3:", failed["error"])

            index.write_text("# Fixed\n", encoding="utf-8")
            output = io.StringIO()
            with redirect_stdout(output):
                preview.poll()
            self.assertIn("Rebuilt documentation preview.", output.getvalue())
            recovered = json.loads(preview.status())
            self.assertNotEqual(initial["revision"], recovered["revision"])
            self.assertIsNone(recovered["error"])

    def test_preview_watcher_survives_transient_source_errors(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            self.assertEqual(0, main(["init", "--root", str(root)]))
            preview = _PreviewBuilder(root=root, output=root / "build" / "docs-site", release="preview")
            preview.build_initial()
            calls: list[int] = []
            original = preview.rebuild_if_changed

            def flaky() -> bool:
                calls.append(len(calls))
                if len(calls) == 1:
                    raise OSError("simulated file lock")
                return original()

            stopped = threading.Event()
            output = io.StringIO()
            with patch.object(preview, "rebuild_if_changed", side_effect=flaky):
                with redirect_stdout(output):
                    thread = threading.Thread(target=_watch_preview, args=(preview, stopped), daemon=True)
                    thread.start()
                    deadline = time.monotonic() + 5
                    while len(calls) < 3 and time.monotonic() < deadline:
                        time.sleep(0.05)
                    stopped.set()
                    thread.join(timeout=2)
            self.assertGreaterEqual(len(calls), 3, "the watcher must keep polling after a transient error")
            self.assertFalse(thread.is_alive())
            self.assertIn("Preview rebuild failed: simulated file lock", output.getvalue())

    def test_preview_watches_every_module_that_shapes_the_built_site(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            preview = _PreviewBuilder(root=root, output=root / "build" / "docs-site", release="preview")
            self.assertEqual(
                {"assets.py", "build.py", "config.py", "documents.py", "highlight.py",
                 "layout_markdown.py", "markdown.py", "palette.py"},
                {path.name for path in preview._renderer_sources},
            )

    def test_preview_rebuilds_when_layout_or_docsprout_configuration_changes(self) -> None:
        for configuration in ("layout.json", "docsprout.json"):
            with self.subTest(configuration=configuration), tempfile.TemporaryDirectory() as temporary:
                root = Path(temporary)
                self.assertEqual(0, main(["init", "--root", str(root)]))
                preview = _PreviewBuilder(root=root, output=root / "build" / "docs-site", release="preview")
                preview.build_initial()

                document = root / "docs" / configuration
                data = json.loads(document.read_text(encoding="utf-8"))
                if configuration == "layout.json":
                    data["navigation"][0]["pages"].append(
                        {"title": "Reference", "path": "reference.md"},
                    )
                    (root / "docs" / "reference.md").write_text("# Reference\n\nContent.", encoding="utf-8")
                else:
                    data["theme"] = {"preset": "purple"}
                document.write_text(json.dumps(data), encoding="utf-8")

                self.assertTrue(preview.rebuild_if_changed(), configuration)
                built = (root / "build" / "docs-site" / "index.html").read_text(encoding="utf-8")
                if configuration == "layout.json":
                    self.assertIn("Reference", built)
                else:
                    self.assertIn("--dk-accent:#7c3aed", built)
                self.assertFalse(preview.rebuild_if_changed())

    def test_preview_rebuilds_when_configured_repository_assets_change(self) -> None:
        for field, value, filename, generated in (
            ("theme", {"custom_css": "custom.css"}, "custom.css", "custom.css"),
            ("identity", {"logo": "logo.svg"}, "logo.svg", "logo.svg"),
            ("banner", {"path": "banner.svg", "alt": "Banner"}, "banner.svg", "banner.svg"),
        ):
            with self.subTest(field=field), tempfile.TemporaryDirectory() as temporary:
                root = Path(temporary)
                docs = root / "docs"
                docs.mkdir()
                (docs / "index.md").write_text("# Home", encoding="utf-8")
                (docs / "docsprout.json").write_text(json.dumps({
                    "schema_version": 1, "project": {"name": "Demo"}, field: value,
                }), encoding="utf-8")
                (docs / "layout.json").write_text(json.dumps({
                    "schema_version": 1,
                    "navigation": [{"title": "Docs", "pages": [{"title": "Home", "path": "index.md"}]}],
                }), encoding="utf-8")
                asset = root / filename
                asset.write_text("original", encoding="utf-8")
                preview = _PreviewBuilder(root=root, output=root / "site", release="preview")
                preview.build_initial()
                asset.write_text("updated asset", encoding="utf-8")

                self.assertTrue(preview.rebuild_if_changed())
                self.assertEqual("updated asset", (root / "site" / "assets" / generated).read_text(encoding="utf-8"))
                self.assertFalse(preview.rebuild_if_changed())

    def test_preview_tracks_newly_configured_asset_paths(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            with redirect_stdout(io.StringIO()):
                main(["init", "--root", str(root)])
            (root / "first.css").write_text("first", encoding="utf-8")
            (root / "second.css").write_text("second", encoding="utf-8")
            primary = root / "docs" / "docsprout.json"
            config = json.loads(primary.read_text(encoding="utf-8"))
            config["theme"]["custom_css"] = "first.css"
            primary.write_text(json.dumps(config), encoding="utf-8")
            preview = _PreviewBuilder(root=root, output=root / "site", release="preview")
            preview.build_initial()

            config["theme"]["custom_css"] = "second.css"
            primary.write_text(json.dumps(config), encoding="utf-8")
            self.assertTrue(preview.rebuild_if_changed())
            (root / "second.css").write_text("second updated", encoding="utf-8")
            self.assertTrue(preview.rebuild_if_changed())
            self.assertEqual("second updated", (root / "site" / "assets" / "custom.css").read_text(encoding="utf-8"))
            (root / "first.css").write_text("no longer used", encoding="utf-8")
            self.assertFalse(preview.rebuild_if_changed())

    def test_preview_retries_a_deleted_configured_asset_when_it_returns(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            with redirect_stdout(io.StringIO()):
                main(["init", "--root", str(root)])
            asset = root / "custom.css"
            asset.write_text("original", encoding="utf-8")
            primary = root / "docs" / "docsprout.json"
            config = json.loads(primary.read_text(encoding="utf-8"))
            config["theme"]["custom_css"] = "custom.css"
            primary.write_text(json.dumps(config), encoding="utf-8")
            preview = _PreviewBuilder(root=root, output=root / "site", release="preview")
            preview.build_initial()

            asset.unlink()
            with self.assertRaisesRegex(DocSproutError, "does not exist"):
                preview.rebuild_if_changed()
            self.assertEqual("original", (root / "site" / "assets" / "custom.css").read_text(encoding="utf-8"))
            asset.write_text("restored asset", encoding="utf-8")
            self.assertTrue(preview.rebuild_if_changed())
            self.assertEqual("restored asset", (root / "site" / "assets" / "custom.css").read_text(encoding="utf-8"))

    def test_the_public_cli_surface_lists_only_operational_commands(self) -> None:
        commands = ("init", "serve", "check", "audit", "build", "build-all", "check-release", "github-pages", "doctor")
        with redirect_stdout(io.StringIO()) as help_output:
            with self.assertRaises(SystemExit) as exit_code:
                main(["--help"])
        self.assertEqual(0, exit_code.exception.code)
        help_text = help_output.getvalue()
        for command in commands:
            self.assertIn(command, help_text)
        for command, options in (
            ("build", ("--output", "--release", "--offline-archive")),
            ("build-all", ("--output",)),
            ("serve", ("--host", "--port")),
            ("github-pages", ("--update",)),
            ("audit", ("--strict", "--format")),
        ):
            with self.subTest(command=command), redirect_stdout(io.StringIO()) as command_help:
                with self.assertRaises(SystemExit):
                    main([command, "--help"])
            for option in options:
                self.assertIn(option, command_help.getvalue())
            self.assertIn("--root", command_help.getvalue())

    def test_serve_does_not_start_when_validation_fails(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            docs = root / "docs"
            docs.mkdir()
            (docs / "docsprout.json").write_text('{"schema_version": 1, "project": {"name": "Broken"}}', encoding="utf-8")
            with patch("docsprout.preview.ThreadingHTTPServer") as server:
                self.assertEqual(1, main(["serve", "--root", str(root)]))
            server.assert_not_called()

    def test_check_reports_excluded_markdown_concisely(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            docs = root / "docs"
            docs.mkdir()
            (docs / "index.md").write_text("# Home", encoding="utf-8")
            (docs / "private.md").write_text("# Private", encoding="utf-8")
            (docs / "docsprout.json").write_text('{"schema_version": 1, "project": {"name": "Demo"}}', encoding="utf-8")
            (docs / "layout.json").write_text('{"schema_version": 1, "unlisted": "exclude", "navigation": [{"title": "Docs", "pages": [{"title": "Home", "path": "index.md"}]}]}', encoding="utf-8")
            output = io.StringIO()

            with redirect_stdout(output):
                self.assertEqual(0, main(["check", "--root", str(root)]))

            self.assertIn("1 unlisted document(s) excluded", output.getvalue())

    def test_doctor_explains_the_next_preview_step(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            with redirect_stdout(io.StringIO()):
                self.assertEqual(0, main(["init", "--root", str(root)]))
            output = io.StringIO()

            with redirect_stdout(output):
                self.assertEqual(0, main(["doctor", "--root", str(root)]))

            self.assertIn("Status: preview-ready", output.getvalue())
            self.assertIn("Next: run docsprout serve.", output.getvalue())

    def test_doctor_explains_the_next_release_step(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            with redirect_stdout(io.StringIO()):
                self.assertEqual(0, main(["init", "--root", str(root)]))
            (root / "docs" / "versions.json").write_text(
                '{"schema_version": 1, "current": "0.2.0", "versions": [{"release": "0.2.0", "source_ref": "v0.2.0"}]}',
                encoding="utf-8",
            )
            self._git(root, "init")
            self._git(root, "config", "user.email", "tests@example.test")
            self._git(root, "config", "user.name", "Tests")
            self._git(root, "add", ".")
            self._git(root, "commit", "-m", "release")
            self._git(root, "tag", "v0.2.0")
            output = io.StringIO()

            with redirect_stdout(output):
                self.assertEqual(0, main(["doctor", "--root", str(root)]))

            self.assertIn("Status: versioned release configured", output.getvalue())
            self.assertIn("Release refs: verified; current v0.2.0 matches HEAD", output.getvalue())
            self.assertIn("Next: follow the pre-publish checklist before publishing.", output.getvalue())

    def test_doctor_reports_a_missing_current_release_tag(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            with redirect_stdout(io.StringIO()):
                self.assertEqual(0, main(["init", "--root", str(root)]))
            (root / "docs" / "versions.json").write_text(
                '{"schema_version": 1, "current": "0.9.0", "versions": [{"release": "0.9.0", "source_ref": "v0.9.0"}]}',
                encoding="utf-8",
            )
            self._git(root, "init")
            self._git(root, "config", "user.email", "tests@example.test")
            self._git(root, "config", "user.name", "Tests")
            self._git(root, "add", ".")
            self._git(root, "commit", "-m", "prepare release")
            output = io.StringIO()

            with redirect_stdout(output):
                self.assertEqual(1, main(["doctor", "--root", str(root)]))

            self.assertIn("ERROR: Release refs:", output.getvalue())
            self.assertIn("Create the tag", output.getvalue())

    def test_check_and_build_report_success_for_initialized_project(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            self.assertEqual(0, main(["init", "--root", str(root)]))
            output = io.StringIO()
            with redirect_stdout(output):
                self.assertEqual(0, main(["check", "--root", str(root)]))
            self.assertIn("Documentation check passed: 1 section(s), 1 page(s)", output.getvalue())
            self.assertEqual(0, main(["build", "--root", str(root), "--output", str(root / "site")]))
            self.assertTrue((root / "site" / "index.html").exists())

    def test_init_preserves_a_legacy_dockit_json_without_creating_a_second_config(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            docs = root / "docs"
            docs.mkdir()
            (docs / "index.md").write_text("# Home", encoding="utf-8")
            (docs / "dockit.json").write_text('{"schema_version": 1, "project": {"name": "Legacy"}}', encoding="utf-8")
            (docs / "layout.json").write_text(
                '{"schema_version": 1, "unlisted": "exclude", "navigation": [{"title": "Start", "pages": [{"title": "Home", "path": "index.md"}]}]}',
                encoding="utf-8",
            )
            output = io.StringIO()

            with redirect_stdout(output):
                self.assertEqual(0, main(["init", "--root", str(root)]))

            self.assertFalse((docs / "docsprout.json").exists())
            self.assertTrue((docs / "dockit.json").exists())
            self.assertIn("Existing configuration was left authoritative", output.getvalue())
            self.assertIn("Change colours, logo and presentation:  docs/dockit.json", output.getvalue())
            self.assertIn("rename docs/dockit.json to docs/docsprout.json", output.getvalue())

    def test_check_fails_with_an_ambiguity_error_when_both_configurations_exist(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            docs = root / "docs"
            docs.mkdir()
            (docs / "index.md").write_text("# Home", encoding="utf-8")
            (docs / "docsprout.json").write_text('{"schema_version": 1, "project": {"name": "Current"}}', encoding="utf-8")
            (docs / "dockit.json").write_text('{"schema_version": 1, "project": {"name": "Legacy"}}', encoding="utf-8")
            (docs / "layout.json").write_text(
                '{"schema_version": 1, "unlisted": "exclude", "navigation": [{"title": "Start", "pages": [{"title": "Home", "path": "index.md"}]}]}',
                encoding="utf-8",
            )
            output = io.StringIO()

            with redirect_stdout(output):
                self.assertEqual(1, main(["check", "--root", str(root)]))

            self.assertIn("both docsprout.json and dockit.json exist", output.getvalue())

    def test_doctor_names_the_legacy_configuration_file_and_rename_step(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            docs = root / "docs"
            docs.mkdir()
            (docs / "index.md").write_text("# Home", encoding="utf-8")
            (docs / "dockit.json").write_text('{"schema_version": 1, "project": {"name": "Legacy"}}', encoding="utf-8")
            (docs / "layout.json").write_text(
                '{"schema_version": 1, "unlisted": "exclude", "navigation": [{"title": "Start", "pages": [{"title": "Home", "path": "index.md"}]}]}',
                encoding="utf-8",
            )
            output = io.StringIO()

            with redirect_stdout(output):
                self.assertEqual(0, main(["doctor", "--root", str(root)]))

            self.assertIn("dockit.json uses the legacy configuration name", output.getvalue())
            self.assertIn("rename it to docs/docsprout.json", output.getvalue())
            self.assertIn("removed in v2.0.0", output.getvalue())

    def test_doctor_does_not_warn_for_the_canonical_configuration_file(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            self.assertEqual(0, main(["init", "--root", str(root)]))
            output = io.StringIO()

            with redirect_stdout(output):
                self.assertEqual(0, main(["doctor", "--root", str(root)]))

            self.assertNotIn("legacy configuration name", output.getvalue())
