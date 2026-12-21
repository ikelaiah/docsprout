import unittest
import io
import json
from pathlib import Path
import tempfile
from contextlib import redirect_stdout

from docsprout.cli import main
from docsprout import __version__


def _write_project(root: Path, pages: dict[str, str], *, layout_pages: list[str] | None = None, home: dict | None = None) -> None:
    docs = root / "docs"
    docs.mkdir(parents=True, exist_ok=True)
    for path, content in pages.items():
        target = root / path if path == "README.md" else docs / path
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(content, encoding="utf-8")
    listed = layout_pages if layout_pages is not None else [path for path in pages if path == "README.md" or path.endswith(".md")]
    navigation = [{"title": "Docs", "pages": [
        {"title": Path(path).stem.title(), "path": path, **({"source": "root"} if path == "README.md" else {})}
        for path in listed
    ]}]
    layout: dict[str, object] = {"schema_version": 1, "unlisted": "exclude", "navigation": navigation}
    if home is not None:
        layout["home"] = home
    (docs / "docsprout.json").write_text('{"schema_version": 1, "project": {"name": "Demo"}}', encoding="utf-8")
    (docs / "layout.json").write_text(json.dumps(layout), encoding="utf-8")


class AuditTests(unittest.TestCase):
    def test_local_report_preserves_json_and_refuses_unrelated_files(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            _write_project(root, {"index.md": "# Home\n[here](bad.md#<script>)", "hidden.md": "# Hidden"},
                           layout_pages=["index.md"])
            report = root / "build/audit.html"
            args = ["audit", "--root", str(root), "--report", "--writing", "--format", "json"]
            stream = io.StringIO()
            with redirect_stdout(stream):
                self.assertEqual(main(args), 1)
            self.assertEqual(json.loads(stream.getvalue())["errors"], 1)
            result = report.read_text(encoding="utf8")
            self.assertIn("docs/index.md:2", result)
            self.assertIn("hidden.md", result)
            self.assertIn("DK105", result)
            self.assertNotIn("<script>", result)
            (root / "docs/index.md").write_text("# Fixed", encoding="utf8")
            with redirect_stdout(io.StringIO()):
                self.assertEqual(main(args), 0)
                report.write_text("my notes", encoding="utf8")
                self.assertEqual(main(args), 2)
            self.assertEqual(report.read_text(encoding="utf8"), "my notes")


    def test_writing_feedback_is_optional_and_ignores_code(self) -> None:
        from docsprout.audit import audit_project

        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            _write_project(root, {"index.md": (
                "# Demo\n\n[Click here](https://example.org)\n![image](https://example.org/photo.png)\n"
                "`[here](https://example.org)`\n\n## Details\n" + "word " * 501
            )})
            self.assertFalse(audit_project(root).findings)
            issues = audit_project(root, writing=True).findings
            self.assertEqual([(i.code, i.line) for i in issues], [("DK105", 3), ("DK106", 4), ("DK107", 7)])
            with redirect_stdout(io.StringIO()):
                self.assertEqual(main(["audit", "--root", str(root), "--writing", "--strict"]), 1)


    def test_intentionally_bad_fixture_exercises_every_audit_rule(self) -> None:
        from docsprout.audit import audit_project

        root = Path(__file__).resolve().parents[1] / "examples" / "audit-fixture"

        findings = audit_project(root).findings

        self.assertEqual(
            ["DK001", "DK002", "DK003", "DK101", "DK004", "DK005", "DK102", "DK103"],
            [finding.code for finding in findings],
        )

    def test_audit_reports_no_findings_for_a_clean_project(self) -> None:
        from docsprout.audit import audit_project

        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            _write_project(root, {"index.md": "# Home\n\n[Guide](guide.md#install)\n", "guide.md": "# Guide\n\n## Install\n"})

            result = audit_project(root)

        self.assertEqual(2, result.pages)
        self.assertEqual((), result.findings)

    def test_audit_warns_when_the_accent_fails_light_page_contrast(self) -> None:
        from docsprout.audit import audit_project

        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            _write_project(root, {"index.md": "# Home\n"})
            (root / "docs" / "docsprout.json").write_text(json.dumps({
                "schema_version": 1,
                "project": {"name": "Loud"},
                "theme": {"accent": "#ffff00"},
            }), encoding="utf-8")

            findings = audit_project(root).findings

        self.assertEqual(["DK104"], [finding.code for finding in findings])
        self.assertEqual("warning", findings[0].severity)
        self.assertEqual("docs/docsprout.json", findings[0].file)
        self.assertIn("#ffff00", findings[0].detail)

    def test_audit_reports_page_anchor_unpublished_asset_and_path_errors(self) -> None:
        from docsprout.audit import audit_project

        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            _write_project(root, {
                "index.md": "# Home\n\n[Missing](missing.md)\n[Private](private.md)\n[Anchor](guide.md#missing)\n![Diagram](images/nope.svg)\n[Outside](../secret.md)\n",
                "guide.md": "# Guide\n\n## Present\n",
                "private.md": "# Private\n",
            }, layout_pages=["index.md", "guide.md"])

            findings = audit_project(root).findings

        self.assertEqual(["DK001", "DK002", "DK003", "DK004", "DK005"], [finding.code for finding in findings])
        self.assertEqual([3, 4, 5, 6, 7], [finding.line for finding in findings])

    def test_audit_accepts_root_readme_valid_assets_and_non_document_urls(self) -> None:
        from docsprout.audit import audit_project

        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            _write_project(root, {
                "README.md": "# Project\n\n[Guide](docs/guide.md#install)\n",
                "guide.md": "# Guide\n\n## Install\n\n![Diagram](images/diagram.svg)\n[Mail](mailto:docs@example.test) [Web](https://example.test)\n",
                "images/diagram.svg": "<svg/>",
            }, layout_pages=["README.md", "guide.md"], home={"path": "guide.md"})

            result = audit_project(root)

        self.assertEqual((), result.findings)

    def test_audit_warns_for_empty_image_alt_heading_jump_and_duplicate_anchor(self) -> None:
        from docsprout.audit import audit_project

        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            _write_project(root, {"index.md": "# Home\n\n![](image.svg)\n\n## One\n\n#### Four\n\n## One\n", "image.svg": "asset"})

            findings = audit_project(root).findings

        self.assertEqual(["DK101", "DK102", "DK103"], [finding.code for finding in findings])

    def test_audit_ignores_markdown_looking_content_in_code_fences(self) -> None:
        from docsprout.audit import audit_project

        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            _write_project(root, {"index.md": "# Home\n\n```markdown\n[Broken](missing.md)\n![](missing.svg)\n```\n"})

            self.assertEqual((), audit_project(root).findings)

    def test_audit_ignores_links_and_images_inside_inline_code(self) -> None:
        from docsprout.audit import audit_project

        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            _write_project(root, {"index.md": "# Home\n\n`[missing](missing.md)`\n\n`![missing](missing.svg)`\n"})

            self.assertEqual((), audit_project(root).findings)

    def test_audit_ignores_links_and_images_inside_inline_math(self) -> None:
        from docsprout.audit import audit_project

        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            _write_project(root, {"index.md": "# Home\n\n$[missing](missing.md)$\n\n$![missing](missing.svg)$\n"})

            self.assertEqual((), audit_project(root).findings)

    def test_audit_ignores_links_inside_display_math_blocks(self) -> None:
        from docsprout.audit import audit_project

        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            _write_project(root, {"index.md": "# Home\n\n$$\n[missing](missing.md)\n$$\n"})

            self.assertEqual((), audit_project(root).findings)

    def test_audit_reports_only_genuine_link_among_protected_spans(self) -> None:
        from docsprout.audit import audit_project

        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            _write_project(root, {"index.md": "# Home\n\n[real missing](missing.md) `[fake](ignored.md)` $[math](ignored-too.md)$\n"})

            findings = audit_project(root).findings

            self.assertEqual(1, len(findings))
            self.assertEqual("DK001", findings[0].code)
            self.assertEqual("missing.md", findings[0].target)

    def test_audit_ignores_links_inside_multiline_inline_code_and_math(self) -> None:
        from docsprout.audit import audit_project
        from docsprout.markdown import render_markdown

        source = "# Home\n\n`start\n[fake](missing.md)\nend`\n\n$start\n[math fake](missing-too.md)\nend$\n"
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            _write_project(root, {"index.md": source})

            self.assertNotIn("<a ", render_markdown(source, lambda target: target).html)
            self.assertEqual((), audit_project(root).findings)

    def test_audit_checks_links_after_an_unmatched_indented_fence_marker(self) -> None:
        from docsprout.audit import audit_project
        from docsprout.markdown import render_markdown

        source = "# Home\n\n  ```\n[Missing](missing.md)\n"
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            _write_project(root, {"index.md": source})

            self.assertIn("<a ", render_markdown(source, lambda target: target).html)
            self.assertEqual([("DK001", 4)], [(finding.code, finding.line) for finding in audit_project(root).findings])

    def test_audit_skips_code_fenced_inside_list_items(self) -> None:
        from docsprout.audit import audit_project

        source = "# Home\n\n1. Example:\n\n   ~~~markdown\n   [Missing](missing.md)\n   ~~~\n\n[Real](gone.md)\n"
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            _write_project(root, {"index.md": source})

            self.assertEqual([("DK001", 9)], [(finding.code, finding.line) for finding in audit_project(root).findings])

    def test_audit_keeps_display_math_open_when_it_contains_backticks(self) -> None:
        from docsprout.audit import audit_project

        source = "# Home\n\n$$\n```\n$$\n[Missing](missing.md)\n"
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            _write_project(root, {"index.md": source})

            self.assertEqual([("DK001", 6)], [(finding.code, finding.line) for finding in audit_project(root).findings])

    def test_audit_does_not_carry_code_spans_across_definition_entries(self) -> None:
        from docsprout.audit import audit_project
        from docsprout.markdown import render_markdown

        source = "# Home\n\n`Term\n: [Missing](missing.md)`\n"
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            _write_project(root, {"index.md": source})

            self.assertIn("<a ", render_markdown(source, lambda target: target).html)
            self.assertEqual([("DK001", 4)], [(finding.code, finding.line) for finding in audit_project(root).findings])

    def test_audit_does_not_carry_code_spans_into_quotes_or_tables(self) -> None:
        from docsprout.audit import audit_project
        from docsprout.markdown import render_markdown

        cases = (
            ("# Home\n\n`Before\n> [Missing](missing.md)`\n", 4),
            ("# Home\n\n`Before\n| Heading |\n| --- |\n| [Missing](missing.md)` |\n", 6),
        )
        for source, line in cases:
            with self.subTest(source=source), tempfile.TemporaryDirectory() as temporary:
                root = Path(temporary)
                _write_project(root, {"index.md": source})

                self.assertIn("<a ", render_markdown(source, lambda target: target).html)
                self.assertEqual([("DK001", line)], [(finding.code, finding.line) for finding in audit_project(root).findings])

    def test_audit_still_checks_genuine_links_and_images(self) -> None:
        from docsprout.audit import audit_project

        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            _write_project(root, {
                "index.md": "# Home\n\n[Missing](missing.md)\n\n![Absent](absent.svg)\n",
            })

            findings = audit_project(root).findings

            self.assertEqual(["DK001", "DK004"], [finding.code for finding in findings])

    def test_audit_reports_missing_local_assets_linked_from_prose(self) -> None:
        from docsprout.audit import audit_project

        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            _write_project(root, {"index.md": "# Home\n\n[Download](files/manual.zip)\n"})

            findings = audit_project(root).findings

        self.assertEqual(["DK004"], [finding.code for finding in findings])
        self.assertEqual("docs/index.md", findings[0].file)
        self.assertEqual(3, findings[0].line)
        self.assertEqual("files/manual.zip", findings[0].target)

    def test_audit_accepts_existing_linked_local_assets(self) -> None:
        from docsprout.audit import audit_project

        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            _write_project(root, {"index.md": "# Home\n\n[Download](files/manual.zip)\n", "files/manual.zip": "archive"})

            self.assertEqual((), audit_project(root).findings)

    def test_audit_reports_unsafe_url_schemes_instead_of_treating_them_as_external(self) -> None:
        from docsprout.audit import audit_project

        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            _write_project(root, {"index.md": "# Home\n\n[Unsafe](javascript:alert(1))\n"})

            findings = audit_project(root).findings

        self.assertEqual("DK005", findings[0].code)

    def test_audit_cli_formats_deterministic_json_and_strict_warnings(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            _write_project(root, {"index.md": "# Home\n\n![](present.svg)\n", "present.svg": "asset"})
            before = {path.relative_to(root): path.read_bytes() for path in root.rglob("*") if path.is_file()}
            output = io.StringIO()
            with redirect_stdout(output):
                self.assertEqual(0, main(["audit", "--root", str(root), "--format", "json"]))
            payload = json.loads(output.getvalue())
            with redirect_stdout(io.StringIO()):
                self.assertEqual(1, main(["audit", "--root", str(root), "--strict"]))
            after = {path.relative_to(root): path.read_bytes() for path in root.rglob("*") if path.is_file()}

        self.assertEqual({"pages": 1, "errors": 0, "warnings": 1}, {key: payload[key] for key in ("pages", "errors", "warnings")})
        self.assertEqual(1, payload["schema_version"])
        self.assertEqual("DK101", payload["findings"][0]["code"])
        self.assertEqual(before, after)

    def test_audit_returns_usage_failure_for_invalid_configuration_and_version_is_available(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            (root / "docs").mkdir()
            (root / "docs" / "docsprout.json").write_text("{}", encoding="utf-8")
            output = io.StringIO()
            with redirect_stdout(output):
                self.assertEqual(2, main(["audit", "--root", str(root)]))

        version = io.StringIO()
        with self.assertRaises(SystemExit) as exit_code, redirect_stdout(version):
            main(["--version"])
        self.assertEqual(0, exit_code.exception.code)
        self.assertIn(__version__, version.getvalue())
