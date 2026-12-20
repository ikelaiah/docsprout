import json
from pathlib import Path
import unittest

from docsprout import __version__
from docsprout.config import THEME_STYLES
from docsprout.layout_markdown import read_markdown_layout


class DocumentationUsabilityTests(unittest.TestCase):
    def setUp(self) -> None:
        self.root = Path(__file__).resolve().parents[1]

    def test_readme_keeps_one_short_path_to_a_local_preview(self) -> None:
        readme = (self.root / "README.md").read_text(encoding="utf-8")

        self.assertLessEqual(len(readme.splitlines()), 200)
        self.assertEqual(1, sum(line.startswith("# ") for line in readme.splitlines()))
        self.assertIn("first site in about 10 minutes", readme)
        self.assertIn("You can stop here", readme)
        self.assertIn("Grow polished documentation from Markdown.", readme)
        self.assertIn(f"docsprout/archive/refs/tags/v{__version__}.zip", readme)
        self.assertNotIn('pip install "docsprout==', readme)

    def test_readme_badges_are_canonical_and_deliberate(self) -> None:
        readme = (self.root / "README.md").read_text(encoding="utf-8")

        expected_badges = (
            "[![CI](https://github.com/ikelaiah/docsprout/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/ikelaiah/docsprout/actions/workflows/ci.yml?query=branch%3Amain)",
            f"[![Docs](https://img.shields.io/website?url=https%3A%2F%2Fikelaiah.github.io%2Fdocsprout%2F{__version__}%2F&label=docs)](https://ikelaiah.github.io/docsprout/{__version__}/)",
            "[![Latest release](https://img.shields.io/github/v/release/ikelaiah/docsprout?display_name=tag&sort=semver)](https://github.com/ikelaiah/docsprout/releases/latest)",
            "[![Python 3.10–3.14](https://img.shields.io/badge/python-3.10%E2%80%933.14-3776AB?logo=python&logoColor=white)](https://github.com/ikelaiah/docsprout/blob/main/docs/qualification.md#supported-python-versions)",
            "[![License: MIT](https://img.shields.io/github/license/ikelaiah/docsprout)](https://github.com/ikelaiah/docsprout/blob/main/LICENSE)",
        )
        for badge in expected_badges:
            with self.subTest(badge=badge):
                self.assertIn(badge, readme)
        self.assertNotIn("python-3.10%2B", readme)

    def test_navigation_puts_learning_before_project_internals(self) -> None:
        layout = read_markdown_layout(self.root / "docs" / "layout.md")
        sections = layout["navigation"]

        def _leaf_paths(entries: list) -> list:
            found: list = []
            for entry in entries:
                if "path" in entry:
                    found.append(entry["path"])
                else:
                    found.extend(_leaf_paths(entry.get("pages", [])))
            return found

        self.assertEqual("Start here", sections[0]["title"])
        self.assertEqual(
            [
                "index.md", "beginners-guide.md", "existing-repository.md", "building.md",
                "writing-great-docs.md", "markdown-showcase.md", "glossary.md", "troubleshooting.md",
            ],
            _leaf_paths(sections[0]["pages"]),
        )
        self.assertEqual(["Start here", "Build your site", "Publish", "Maintainer reference"], [section["title"] for section in sections])
        self.assertGreater(
            next(index for index, section in enumerate(sections) if section["title"] == "Maintainer reference"),
            next(index for index, section in enumerate(sections) if section["title"] == "Publish"),
        )
        by_title = {section["title"]: _leaf_paths(section["pages"]) for section in sections}
        self.assertIn("architecture.md", by_title["Maintainer reference"])
        self.assertIn("decisions/0012-brand-hero-and-proven-contrast.md", by_title["Maintainer reference"])
        start_groups = [entry["title"] for entry in sections[0]["pages"] if "pages" in entry]
        self.assertIn("Quickstart", start_groups)
        self.assertIn("Writing documentation", start_groups)
        self.assertTrue(next(entry for entry in sections[0]["pages"] if entry["title"] == "Quickstart")["expanded"])

    def test_recommended_layouts_use_the_explicit_modern_contract(self) -> None:
        layouts = {
            "minimal example": self.root / "examples" / "minimal" / "docs" / "layout.json",
            "single-version example": self.root / "examples" / "single-version" / "docs" / "layout.json",
            "historical example": self.root / "examples" / "historical" / "docs" / "layout.json",
            "visual fixture": self.root / "examples" / "visual-fixtures" / "docs" / "layout.json",
            "audit fixture": self.root / "examples" / "audit-fixture" / "docs" / "layout.json",
        }

        for name, path in layouts.items():
            with self.subTest(name=name):
                layout = json.loads(path.read_text(encoding="utf-8"))
                self.assertEqual({"path": "index.md"}, layout["home"])
                self.assertEqual("exclude", layout["unlisted"])
        markdown_layout = read_markdown_layout(self.root / "docs" / "layout.md")
        self.assertFalse((self.root / "docs" / "layout.json").exists())
        self.assertEqual({"path": "index.md"}, markdown_layout["home"])
        self.assertEqual("exclude", markdown_layout["unlisted"])

    def test_release_metadata_and_version_manifest_agree(self) -> None:
        manifest = json.loads((self.root / "docs" / "versions.json").read_text(encoding="utf-8"))

        self.assertEqual("1.10.0", __version__)
        self.assertEqual(__version__, manifest["current"])
        self.assertEqual(f"v{__version__}", manifest["versions"][0]["source_ref"])

        pyproject = (self.root / "pyproject.toml").read_text(encoding="utf-8")
        self.assertIn('name = "docsprout"', pyproject)
        self.assertIn('version = "1.10.0"', pyproject)
        self.assertIn('license = "MIT"', pyproject)
        self.assertIn('name = "DocSprout contributors"', pyproject)
        self.assertNotIn('Development Status :: 3 - Alpha', pyproject)
        self.assertIn('Development Status :: 5 - Production/Stable', pyproject)

    def test_beginner_guide_explains_the_docs_index_home_choice(self) -> None:
        beginner = (self.root / "docs" / "beginners-guide.md").read_text(encoding="utf-8")

        self.assertIn("for a project that starts with `docs/index.md`", beginner)
        self.assertIn('"path": "index.md"', beginner)
        self.assertIn('"unlisted": "exclude"', beginner)

    def test_qualification_leads_with_current_support(self) -> None:
        qualification = (self.root / "docs" / "qualification.md").read_text(encoding="utf-8")
        introduction = qualification.split("## Supported Python versions", 1)[0]

        self.assertIn("## Current support at a glance", introduction)
        self.assertIn("Python 3.10–3.14", introduction)
        self.assertIn("Linux, Windows and macOS", introduction)
        self.assertNotIn("The v0.17 and v0.18 matrices", introduction)

    def test_writing_guide_is_language_neutral_and_result_focused(self) -> None:
        guide = (self.root / "docs" / "writing-great-docs.md").read_text(encoding="utf-8")
        words = " ".join(guide.split())

        self.assertIn("Pascal, Python, JavaScript or something else", words)
        self.assertIn("This page helps **[person]** to **[result]**", guide)
        self.assertIn("Show what success looks like", guide)

    def test_beginner_add_page_guidance_preserves_the_existing_home_entry(self) -> None:
        beginner = (self.root / "docs" / "beginners-guide.md").read_text(encoding="utf-8")
        configuration = (self.root / "docs" / "configuration.md").read_text(encoding="utf-8")

        add_page_section = beginner.split("## 5. Add one useful page", 1)[1].split("## 6.", 1)[0]
        example = add_page_section.split("```json\n", 1)[1].split("\n```", 1)[0]
        layout = json.loads(example)
        self.assertEqual({"path": "README.md", "source": "root"}, layout["home"])
        self.assertEqual("exclude", layout["unlisted"])
        self.assertEqual(
            [
                {"title": "Overview", "path": "README.md", "source": "root"},
                {"title": "Quick start", "path": "quick-start.md"},
            ],
            layout["navigation"][0]["pages"],
        )
        self.assertIn('The repository-root `README.md` uses `"source": "root"`', beginner)
        self.assertIn('The repository-root README and `docs/README.md` are separate pages.', configuration)
        machine = (self.root / "docs" / "machine-contracts.md").read_text(encoding="utf-8")
        self.assertIn('Page identity is the pair `(source, path)`', machine)

    def test_docs_project_demonstrates_its_homepage_configuration(self) -> None:
        config = json.loads((self.root / "docs" / "docsprout.json").read_text(encoding="utf-8"))
        guide = (self.root / "docs" / "homepage-recipes.md").read_text(encoding="utf-8")

        self.assertEqual(
            [
                "Existing-project friendly",
                "Polished with little setup",
                "Versioned documentation",
                "Offline/local assets",
            ],
            [card["title"] for card in config["homepage"]["capabilities"]],
        )
        self.assertFalse(config["homepage"]["sections"]["release_context"])
        self.assertIn("The home page is the Markdown document selected by `layout.json.home`", guide)
        self.assertIn("## See it in DocSprout", guide)

    def test_docs_project_dogfoods_its_identity_configuration(self) -> None:
        config = json.loads((self.root / "docs" / "docsprout.json").read_text(encoding="utf-8"))
        customisation = (self.root / "docs" / "customisation.md").read_text(encoding="utf-8")

        self.assertEqual("purple", config["theme"]["preset"])
        self.assertEqual("docs/assets/docsprout-mark.svg", config["identity"]["logo"])
        self.assertTrue((self.root / config["identity"]["logo"]).is_file())
        self.assertEqual("Built with DocSprout.", config["identity"]["footer"])
        self.assertEqual(
            [{"label": "Project", "url": "https://github.com/ikelaiah/docsprout"}],
            config["identity"]["links"],
        )
        self.assertIn("### Before (default configuration)", customisation)
        self.assertIn("### After (DocSprout's own configuration)", customisation)
        self.assertIn("blue colour preset", customisation)
        self.assertIn("no custom identity footer or link", customisation)

    def test_banner_guide_points_to_the_maintained_banner_fixture(self) -> None:
        config = json.loads(
            (self.root / "examples" / "visual-fixtures" / "docs" / "docsprout.json").read_text(encoding="utf-8")
        )
        themes = (self.root / "docs" / "themes.md").read_text(encoding="utf-8")
        fixtures = (self.root / "docs" / "visual-fixtures.md").read_text(encoding="utf-8")

        self.assertEqual("docs/assets/visual-fixture-banner.svg", config["banner"]["path"])
        fixture_root = self.root / "examples" / "visual-fixtures"
        self.assertTrue((fixture_root / config["banner"]["path"]).is_file())
        self.assertIn("[visual fixture](visual-fixtures.md)", themes)
        self.assertIn("visual-fixture-banner.svg", fixtures)
        self.assertIn("1200×240", fixtures)

    def test_docs_project_demonstrates_its_banner_configuration(self) -> None:
        config = json.loads((self.root / "docs" / "docsprout.json").read_text(encoding="utf-8"))
        index = (self.root / "docs" / "index.md").read_text(encoding="utf-8")
        configuration = (self.root / "docs" / "configuration.md").read_text(encoding="utf-8")
        recipes = (self.root / "docs" / "homepage-recipes.md").read_text(encoding="utf-8")

        self.assertEqual("docs/assets/docsprout-mountain-banner.jpg", config["banner"]["path"])
        self.assertTrue((self.root / config["banner"]["path"]).is_file())
        self.assertNotIn("docsprout-mountain-banner.jpg", index)
        self.assertIn(f'"{config["banner"]["path"]}"', recipes)
        self.assertIn("[`banner`](#add-a-home-page-banner)", configuration)
        self.assertIn("`banner` is top-level, not a `homepage` value", recipes)

    def test_asset_examples_require_creating_the_file_first(self) -> None:
        pages = {
            name: " ".join((self.root / "docs" / name).read_text(encoding="utf-8").split())
            for name in ("configuration.md", "themes.md", "homepage-recipes.md", "custom-css.md")
        }

        self.assertIn("Save the image inside your repository", pages["configuration.md"])
        self.assertIn("Save the image inside your repository first", pages["themes.md"])
        self.assertIn("Save the banner image in your repository first", pages["homepage-recipes.md"])
        self.assertIn("Create the stylesheet inside your repository", pages["custom-css.md"])
        for name, text in pages.items():
            with self.subTest(page=name):
                self.assertIn("validation error", text)

    def test_theme_guide_points_to_maintained_exact_colour_and_style_examples(self) -> None:
        minimal = json.loads((self.root / "examples" / "minimal" / "docs" / "docsprout.json").read_text(encoding="utf-8"))
        single_version = json.loads(
            (self.root / "examples" / "single-version" / "docs" / "docsprout.json").read_text(encoding="utf-8")
        )
        themes = (self.root / "docs" / "themes.md").read_text(encoding="utf-8")

        self.assertEqual("#0f766e", minimal["theme"]["accent"])
        self.assertEqual("#0891b2", minimal["theme"]["accent_secondary"])
        self.assertEqual("paper", single_version["theme"]["style"])
        self.assertIn("[minimal example]", themes)
        self.assertIn("[single-version example]", themes)

    def test_theme_comparison_links_every_style_and_mode_to_its_full_size_preview(self) -> None:
        guide = (self.root / "docs" / "themes.md").read_text(encoding="utf-8")
        for style in THEME_STYLES:
            for mode in ("light", "dark"):
                with self.subTest(style=style, mode=mode):
                    asset = f"assets/theme-previews/{style}-{mode}.png"
                    self.assertIn(f"]({asset})]({asset})", guide)
                    self.assertTrue((self.root / "docs" / asset).is_file())

    def test_style_lists_cover_every_supported_visual_style(self) -> None:
        pages = {
            name: (self.root / "docs" / name).read_text(encoding="utf-8")
            for name in ("themes.md", "configuration.md", "glossary.md", "troubleshooting.md")
        }

        for name, text in pages.items():
            for style in sorted(THEME_STYLES):
                with self.subTest(page=name, style=style):
                    self.assertIn(f"`{style}`", text)

    def test_configuration_documents_metadata_homepage_defaults_and_archives(self) -> None:
        configuration = (self.root / "docs" / "configuration.md").read_text(encoding="utf-8")
        checklist = (self.root / "docs" / "pre-publish-checklist.md").read_text(encoding="utf-8")
        fixture_guide = (self.root / "docs" / "visual-fixtures.md").read_text(encoding="utf-8")
        minimal = json.loads((self.root / "examples" / "minimal" / "docs" / "docsprout.json").read_text(encoding="utf-8"))

        self.assertIn("becomes each generated page's description metadata", configuration)
        self.assertIn("becomes the home page hero's **Repository** action", configuration)
        self.assertIn("does not render it anywhere", configuration)
        self.assertIn("| `capabilities` | `true` |", configuration)
        self.assertIn("| `banner` | `true` |", configuration)
        self.assertIn("| `introduction` | `true` |", configuration)
        self.assertIn("| `release_context` | `false` |", configuration)
        self.assertIn("`--offline-archive`", checklist)
        self.assertIn("deterministic ZIP", checklist)
        self.assertEqual("compact", minimal["layout"]["content_width"])
        self.assertIn("maintained minimal example uses `compact`", configuration)
        self.assertIn("maintained minimal example uses `compact`", fixture_guide)

    def test_github_pages_guide_leads_with_the_one_command_setup_path(self) -> None:
        readme = (self.root / "README.md").read_text(encoding="utf-8")
        guide = (self.root / "docs" / "github-pages.md").read_text(encoding="utf-8")
        guide_words = " ".join(guide.split())

        self.assertIn("docsprout github-pages", readme)
        self.assertIn("## GitHub Pages in one command", guide)
        self.assertIn("Settings → Pages → Source → GitHub Actions", guide_words)
        self.assertIn("DocSprout prepares GitHub; the maintainer controls Git.", guide)
        self.assertIn("docsprout github-pages --update", guide)
        self.assertIn("does not commit or push", guide)
        self.assertIn("## Advanced: manual and historical workflows", guide)
        self.assertIn("Pre-rebrand workflows", guide)

    def test_qualification_document_matches_the_ci_contract(self) -> None:
        qualification = (self.root / "docs" / "qualification.md").read_text(encoding="utf-8")
        readme = (self.root / "README.md").read_text(encoding="utf-8")
        ci = (self.root / ".github" / "workflows" / "ci.yml").read_text(encoding="utf-8")

        self.assertIn("docs/qualification.md", readme)
        for version in ("3.10", "3.11", "3.12", "3.13", "3.14"):
            self.assertIn(version, qualification)
            self.assertIn(f"'{version}'", ci)
        for operating_system in ("Linux", "Windows", "macOS"):
            self.assertIn(operating_system, qualification)
        self.assertIn("wheel", qualification)
        self.assertIn("sdist", qualification)
        self.assertIn("## Manual browser/keyboard matrix", qualification)
        self.assertIn("# Qualification evidence for DocSprout v1.10.0", qualification)
        self.assertIn("Playwright reader checks run in CI", qualification)
        self.assertIn("ruff check", qualification)
        self.assertIn("ruff check .", ci)

    def test_guides_document_the_hero_and_the_contrast_proof(self) -> None:
        themes = (self.root / "docs" / "themes.md").read_text(encoding="utf-8")
        recipes = (self.root / "docs" / "homepage-recipes.md").read_text(encoding="utf-8")
        audit = (self.root / "docs" / "audit.md").read_text(encoding="utf-8")
        decision = self.root / "docs" / "decisions" / "0012-brand-hero-and-proven-contrast.md"

        self.assertIn("## One accent is enough", themes)
        self.assertIn("WCAG AA", themes)
        self.assertIn("## The automatic hero", recipes)
        self.assertIn("**Get started**", recipes)
        self.assertIn("DK104", audit)
        self.assertTrue(decision.is_file())

    def test_v1_five_promises_and_contract_are_explicit(self) -> None:
        readme = (self.root / "README.md").read_text(encoding="utf-8")
        roadmap = (self.root / "ROADMAP.md").read_text(encoding="utf-8")
        architecture = (self.root / "docs" / "architecture.md").read_text(encoding="utf-8")
        machine = (self.root / "docs" / "machine-contracts.md").read_text(encoding="utf-8")
        qualification = (self.root / "docs" / "qualification.md").read_text(encoding="utf-8")
        contributing = (self.root / "CONTRIBUTING.md").read_text(encoding="utf-8")
        decision = (self.root / "docs" / "decisions" / "0010-v1-stable-contract.md").read_text(encoding="utf-8")

        for promise in (
            "Easy to use", "Easy to learn", "Easy to look good",
            "Easy to create from existing repositories", "Easy to maintain",
        ):
            with self.subTest(promise=promise):
                self.assertIn(promise, readme + roadmap + qualification)
        self.assertIn("## v1.0 — Stable Contract", roadmap)
        self.assertIn("Release branches", contributing)
        self.assertIn("Compatibility policy", architecture)
        self.assertIn("Schema-version-1 configuration", machine)
        self.assertIn("1.x compatibility policy", machine)
        self.assertIn("0010", decision)

    def test_source_modules_avoid_pathologically_long_lines(self) -> None:
        limit = 1000
        for path in sorted((self.root / "src" / "docsprout").glob("*.py")):
            for number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), start=1):
                self.assertLessEqual(
                    len(line), limit,
                    f"{path.name}:{number} has {len(line)} characters; extract a readable helper or data fragment",
                )

    def test_build_guide_documents_options_archives_and_doctor(self) -> None:
        guide = (self.root / "docs" / "building.md").read_text(encoding="utf-8")
        readme = (self.root / "README.md").read_text(encoding="utf-8")

        self.assertIn("docsprout build --release 1.10.0 --offline-archive", guide)
        historical = (self.root / "docs" / "building.md").read_text(encoding="utf-8")
        self.assertIn("the previous complete site remains available", " ".join(historical.split()))
        self.assertIn("`--root <folder>`", guide)
        self.assertIn("Status: preview-ready", guide)
        self.assertIn("docs/building.md", readme)

    def test_historical_spec_and_glossary_stay_self_describing(self) -> None:
        spec = (self.root / "docs" / "spec.md").read_text(encoding="utf-8")
        analysis = (self.root / "docs" / "architecture-analysis.md").read_text(encoding="utf-8")
        glossary = (self.root / "docs" / "glossary.md").read_text(encoding="utf-8")

        self.assertIn("historical record of the original v0.3.0 objectives", " ".join(spec.split()))
        self.assertIn("maintainer history, not adoption guidance", " ".join(analysis.split()))
        for term in (
            "Audit", "Banner", "Capability cards", "Check", "Doctor",
            "`docsprout.json`", "`layout.json`", "Mode", "Navigation",
            "Preset", "Route", "Section", "Style", "Token (`--dk-*`)",
            "Version manifest",
        ):
            with self.subTest(term=term):
                self.assertIn(f"\n{term}\n", glossary)

    def test_troubleshooting_guide_maps_messages_to_fixes(self) -> None:
        troubleshooting = (self.root / "docs" / "troubleshooting.md").read_text(encoding="utf-8")

        for message in (
            "both docsprout.json and dockit.json exist",
            "not owned by DocSprout",
            "not managed by DocSprout",
            "does not match HEAD",
            "docsprout github-pages --update",
            "invalid JSON",
            "must be a non-empty string",
            "asset '...' does not exist",
            "unclosed fenced code block",
            "unsupported admonition",
            "invalid version manifest",
        ):
            with self.subTest(message=message):
                self.assertIn(message, troubleshooting)

    def test_stable_contract_guides_and_examples_are_maintained(self) -> None:
        layout = read_markdown_layout(self.root / "docs" / "layout.md")

        def _leaf_paths(entries: list) -> list:
            found: list = []
            for entry in entries:
                if "path" in entry:
                    found.append(entry["path"])
                else:
                    found.extend(_leaf_paths(entry.get("pages", [])))
            return found

        pages = [path for section in layout["navigation"] for path in _leaf_paths(section["pages"])]
        machine = (self.root / "docs" / "machine-contracts.md").read_text(encoding="utf-8")
        custom_css = (self.root / "docs" / "custom-css.md").read_text(encoding="utf-8")
        themes = (self.root / "docs" / "themes.md").read_text(encoding="utf-8")
        configuration = (self.root / "docs" / "configuration.md").read_text(encoding="utf-8")
        fixture_config = json.loads(
            (self.root / "examples" / "visual-fixtures" / "docs" / "docsprout.json").read_text(encoding="utf-8")
        )

        self.assertIn("custom-css.md", pages)
        self.assertIn("machine-contracts.md", pages)
        self.assertEqual("docs/assets/custom.css", fixture_config["theme"]["custom_css"])
        self.assertTrue((self.root / "examples" / "visual-fixtures" / "docs" / "assets" / "custom.css").is_file())
        self.assertIn("--dk-accent", custom_css)
        self.assertIn("schema_version", machine)
        self.assertIn("search-index.json", machine)
        self.assertIn("--dk-focus-ring", themes)
        self.assertIn("theme.custom_css", custom_css)
        self.assertIn("theme.custom_css", configuration)
        self.assertIn("Did you mean", configuration)
        self.assertIn("stable customisation contract", machine)

    def test_migration_guide_covers_every_release_through_v018_and_the_1x_checklist(self) -> None:
        migration = (self.root / "docs" / "migration.md").read_text(encoding="utf-8")

        for release in ("v0.1.0", "v0.2.0", "v0.3.0", "v0.4.0", "v0.5.0", "v0.6.0", "v0.7.0",
                        "v0.8.0", "v0.9.0", "v0.10.0", "v0.11.0", "v0.12.0", "v0.13.0", "v0.14.0",
                        "v0.15.0", "v0.16.0", "v0.17.0", "v0.18.0"):
            self.assertIn(release, migration, release)
        self.assertIn("v0.17.0 to v0.18.0", migration)
        self.assertIn("--dk-bg", migration)
        self.assertIn("search-index.json", migration)
        self.assertIn("## 0.x to 1.x upgrade checklist", migration)
        self.assertIn("v1.0.0", migration)
        self.assertIn("## DocKit to DocSprout (1.x rebrand)", migration)
        self.assertIn("docs/dockit.json", migration)

    def test_init_guidance_documents_the_declarative_mental_model(self) -> None:
        readme = (self.root / "README.md").read_text(encoding="utf-8")

        self.assertIn("The mental model from here on", readme)
        self.assertIn("layout.json", readme)
        self.assertIn("docsprout.json", readme)
        self.assertIn("DocSprout commands for editing pages, sections or themes", readme)

    def test_markdown_showcase_documents_supported_blockquotes_strikethrough_and_rules(self) -> None:
        showcase = (self.root / "docs" / "markdown-showcase.md").read_text(encoding="utf-8")

        # Stale v1.1.5 claims must not return: these features are supported.
        for stale in (
            "It appears as text starting with `>`, not as a quotation",
            "A horizontal rule has no form",
            "Strikethrough is not available",
            "Strikethrough is unavailable",
            "The tildes stay visible",
        ):
            with self.subTest(stale=stale):
                self.assertNotIn(stale, showcase)

        # Canonical supported examples must be present (prose may evolve).
        for example in (
            "> An ordinary quotation.",
            "> A second paragraph in the same quotation.",
            "Use ~~deleted words~~ sparingly.",
            "`![mark](assets/docsprout-mark.svg)`",
            "`[Build](building.md)`",
            "`**bold**`",
            "`~~deleted~~`",
            "`$x^2$`",
        ):
            with self.subTest(example=example):
                self.assertIn(example, showcase)

        # Horizontal-rule forms accepted by the renderer must be documented.
        self.assertIn("## Horizontal rules", showcase)
        self.assertIn("---", showcase)
        self.assertIn("***", showcase)
        self.assertIn("___", showcase)

        # Ordinary quotations and admonitions are both supported but distinct.
        self.assertIn("## Blockquotes", showcase)
        self.assertIn("> [!NOTE]", showcase)
        self.assertIn("<blockquote>", showcase)
