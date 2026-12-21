import html
import json
import re
import tempfile
import unittest
from html.parser import HTMLParser
from pathlib import Path

from docsprout.build import build_site
from docsprout.markdown import render_markdown


class _ImageCollector(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.images: list[dict[str, str]] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        if tag == "img":
            self.images.append({name: value or "" for name, value in attrs})


class MarkdownTests(unittest.TestCase):
    def test_table_separators_preserve_code_math_and_empty_cells(self) -> None:
        source = (
            "| `A | B` | Formula | Result |\n"
            "| --- | --- | --- |\n"
            "| `left | right` | $P(A|B)$ ||\n"
            "|| $|x|$ | `[Example](missing.md)` |"
        )
        rendered = render_markdown(source, self.fail)

        self.assertIn('<th><code>A | B</code></th><th>Formula</th><th>Result</th>', rendered.html)
        self.assertEqual(6, rendered.html.count('<td>'))
        self.assertIn('<td><code>left | right</code></td>', rendered.html)
        self.assertIn('data-tex="P(A|B)"', rendered.html)
        self.assertIn('<td></td></tr><tr><td></td>', rendered.html)
        self.assertIn('data-tex="|x|"', rendered.html)

    def test_typographic_punctuation_reaches_prose_but_not_code_math_or_link_targets(self) -> None:
        rendered = render_markdown(
            "Quotes \"like this\" and an apostrophe don't stop a dash --- or an en dash -- "
            "or an ellipsis... Keep `--flag`, `don't` and $a--b$ exact, "
            "and [the label -- here](a--b.md).",
            lambda target: target,
        )

        self.assertIn("“like this”", rendered.html)
        self.assertIn("don’t", rendered.html)
        self.assertIn("—", rendered.html)
        self.assertIn("–", rendered.html)
        self.assertIn("…", rendered.html)
        self.assertIn("<code>--flag</code>", rendered.html)
        self.assertIn("<code>don't</code>", rendered.html)
        self.assertIn('data-tex="a--b"', rendered.html)
        self.assertIn('href="a--b.md"', rendered.html)
        self.assertIn("the label – here", rendered.html)

    def test_disambiguates_repeated_heading_slugs_with_a_stable_suffix(self) -> None:
        rendered = render_markdown("## Setup\n\nFirst.\n\n## Setup\n\nSecond.", lambda target: target)

        self.assertEqual(
            ("setup", "setup-2"),
            tuple(identifier for _level, _text, identifier in rendered.headings),
        )
        self.assertIn('id="setup"', rendered.html)
        self.assertIn('id="setup-2"', rendered.html)

    def test_renders_safe_task_lists_for_documentation_checklists(self) -> None:
        rendered = render_markdown("- [ ] Write guide\n- [x] Run check", lambda target: target)

        self.assertIn('class="task-list"', rendered.html)
        self.assertIn('aria-label="Incomplete"', rendered.html)
        self.assertIn('aria-label="Complete"', rendered.html)

    def test_renders_github_style_admonitions_without_the_bang(self) -> None:
        rendered = render_markdown("> [!IMPORTANT] Keep history accurate.", lambda target: target)

        self.assertIn('class="admonition important"', rendered.html)
        self.assertIn("<strong>Important</strong>", rendered.html)

    def test_keeps_wrapped_list_item_content_in_the_same_list_item(self) -> None:
        rendered = render_markdown(
            "- Follow the\n  [beginner's guide](beginners-guide.md).\n- Then build the site.",
            lambda target: target,
        )

        self.assertEqual(
            rendered.html,
            '<ul><li>Follow the <a href="beginners-guide.md">beginner’s guide</a>.</li><li>Then build the site.</li></ul>',
        )

    def test_preserves_indented_nested_lists_inside_their_parent_item(self) -> None:
        rendered = render_markdown(
            "- Parent\n  - Child\n  - Another child\n- Sibling",
            lambda target: target,
        )

        self.assertEqual(
            rendered.html,
            "<ul><li>Parent<ul><li>Child</li><li>Another child</li></ul></li><li>Sibling</li></ul>",
        )

    def test_keeps_following_quote_lines_inside_an_admonition(self) -> None:
        rendered = render_markdown(
            "> [!TIP] Start with one page.\n> It takes only a few minutes.",
            lambda target: target,
        )

        self.assertEqual(
            rendered.html,
            '<aside class="admonition tip"><strong>Tip</strong><p>Start with one page. It takes only a few minutes.</p></aside>',
        )

    def test_ordered_lists_preserve_the_first_step_number(self) -> None:
        for marker in ("3.", "3)", "0."):
            with self.subTest(marker=marker):
                rendered = render_markdown(f"{marker} Resume here\n1. Continue", lambda target: target)
                self.assertEqual(
                    f'<ol start="{marker[:-1]}"><li>Resume here</li><li>Continue</li></ol>',
                    rendered.html,
                )

    def test_mixed_nested_lists_remain_children_of_the_same_parent(self) -> None:
        rendered = render_markdown(
            "- Parent\n  - Materials\n    - Detail\n  3. Assemble\n  4. Inspect\n- Sibling",
            lambda target: target,
        )
        self.assertEqual(
            '<ul><li>Parent<ul><li>Materials<ul><li>Detail</li></ul></li></ul>'
            '<ol start="3"><li>Assemble</li><li>Inspect</li></ol></li><li>Sibling</li></ul>',
            rendered.html,
        )

    def test_marks_inline_display_and_fenced_math_for_katex(self) -> None:
        rendered = render_markdown(
            "Inline $x^2$\n\n$$\n\\int_0^1 x dx\n$$\n\n```math\n\\frac{a}{b}\n```",
            lambda target: target,
        )

        self.assertIn('class="math-inline" data-tex="x^2"', rendered.html)
        self.assertIn('class="math-display" data-tex="\\int_0^1 x dx"', rendered.html)
        self.assertIn('class="math-display" data-tex="\\frac{a}{b}"', rendered.html)

    def test_renders_safe_definition_lists_for_reference_prose(self) -> None:
        rendered = render_markdown(
            "Widget\n: A reusable **component**.\n\nUnsafe <term>\n: Escaped <description>.",
            lambda target: target,
        )

        self.assertIn("<dl><dt>Widget</dt><dd>A reusable <strong>component</strong>.</dd>", rendered.html)
        self.assertIn("<dt>Unsafe &lt;term&gt;</dt><dd>Escaped &lt;description&gt;.</dd>", rendered.html)

    def test_code_metadata_preserves_contents_and_escapes_filename(self) -> None:
        source = '```pascal {file=a&b.pas numbers highlight=2-3}\nbegin\n  WriteLn(1);\nend.\n```'
        result = render_markdown(source, str).html
        self.assertIn('data-file="a&amp;b.pas"', result)
        self.assertEqual(2, result.count('class="code-line marked"'))
        self.assertEqual("begin\n  WriteLn(1);\nend.", html.unescape(re.sub("<[^>]+>", "", result)))
        from docsprout.errors import DocSproutError
        with self.assertRaisesRegex(DocSproutError, "highlight"):
            render_markdown(source.replace("2-3", "3-9"), str)

    def test_highlights_supported_fenced_code_without_trusting_source_html(self) -> None:
        rendered = render_markdown(
            "```json\n{\"enabled\": true, \"label\": \"<safe>\"}\n```\n\n"
            "```pascal\nprogram Demo;\nbegin\n  WriteLn('hello');\nend.\n```",
            lambda target: target,
        )

        self.assertIn('class="language-json syntax-highlight"', rendered.html)
        self.assertIn('<span class="tok-property">&quot;enabled&quot;</span>', rendered.html)
        self.assertIn('<span class="tok-boolean">true</span>', rendered.html)
        self.assertIn('&lt;safe&gt;', rendered.html)
        self.assertIn('<span class="tok-keyword">program</span>', rendered.html)
        self.assertIn('<span class="tok-function">WriteLn</span>', rendered.html)

    def test_highlights_documented_languages_and_keeps_unknown_fences_plain(self) -> None:
        rendered = render_markdown(
            "```fpc\nbegin WriteLn('hello'); end.\n```\n\n"
            "```python\ndef greet():\n  print('hello')\n```\n\n"
            "```bash\necho hello\n```\n\n"
            "```yaml\nenabled: true\n```\n\n"
            "```markdown\n# Heading\n```\n\n"
            "```text\n<plain>\n```",
            lambda target: target,
        )

        self.assertIn('class="language-fpc syntax-highlight"', rendered.html)
        self.assertIn('<span class="tok-keyword">def</span>', rendered.html)
        self.assertIn('<span class="tok-function">echo</span>', rendered.html)
        self.assertIn('<span class="tok-property">enabled</span>', rendered.html)
        self.assertIn('<span class="tok-heading"># Heading</span>', rendered.html)
        self.assertIn('<pre class="language-text"><code>&lt;plain&gt;</code></pre>', rendered.html)


def _collect_images(output: str) -> list[dict[str, str]]:
    collector = _ImageCollector()
    collector.feed(output)
    return collector.images


def _assert_single_safe_image(output: str, *, src: str, alt_text: str) -> dict[str, str]:
    tags = re.findall(r"<img\b[^>]*>", output)
    assert len(tags) == 1, f"expected one image element, found {tags!r} in {output!r}"
    assert re.fullmatch(r'<img src="[^"]*" alt="[^"]*">', tags[0]), f"image element is not one safe element: {tags[0]!r}"
    images = _collect_images(output)
    assert len(images) == 1, f"expected one parsed image, found {images!r}"
    image = images[0]
    assert set(image) == {"src", "alt"}, f"image has unexpected attributes: {image!r}"
    assert "onerror" not in image and "onclick" not in image, f"injected event attribute: {image!r}"
    assert image["src"] == src, f"unexpected src: {image!r}"
    assert image["alt"] == alt_text, f"unexpected alt text: {image!r}"
    return image


class ImageAltEscapingTests(unittest.TestCase):
    def test_ordinary_alt_text_is_preserved(self) -> None:
        rendered = render_markdown("![Normal diagram](images/diagram.svg)", lambda target: target)

        _assert_single_safe_image(rendered.html, src="images/diagram.svg", alt_text="Normal diagram")
        self.assertIn('alt="Normal diagram"', rendered.html)

    def test_quoted_alt_text_keeps_typography_without_breakout(self) -> None:
        rendered = render_markdown('![A "quoted" diagram](images/diagram.svg)', lambda target: target)

        # Straight quotes in prose become typographic quotes, which stay literal in the attribute.
        _assert_single_safe_image(rendered.html, src="images/diagram.svg", alt_text="A “quoted” diagram")
        self.assertIn('alt="A “quoted” diagram"', rendered.html)

    def test_special_characters_are_escaped_without_double_escaping(self) -> None:
        rendered = render_markdown("![Fish & chips <diagram>](images/diagram.svg)", lambda target: target)

        _assert_single_safe_image(rendered.html, src="images/diagram.svg", alt_text="Fish & chips <diagram>")
        self.assertIn('alt="Fish &amp; chips &lt;diagram&gt;"', rendered.html)
        self.assertNotIn("&amp;amp;", rendered.html)

    def test_malicious_alt_cannot_inject_attributes(self) -> None:
        payloads = [
            '![x" onerror="alert(1)](images/diagram.svg)',
            "![x' onclick='alert(1)](images/diagram.svg)",
            '![a "\' <>& onclick="alert(1)" onerror=\'alert(1)](images/diagram.svg)',
        ]
        for source in payloads:
            with self.subTest(source=source):
                rendered = render_markdown(source, lambda target: target)
                images = _collect_images(rendered.html)
                self.assertEqual(1, len(images))
                image = images[0]
                self.assertEqual({"src", "alt"}, set(image))
                self.assertNotIn("onerror", image)
                self.assertNotIn("onclick", image)
                self.assertEqual("images/diagram.svg", image["src"])
                # The payload text stays as text inside alt; it must not become markup.
                self.assertIn("onerror" if "onerror" in source else "onclick", html.unescape(image["alt"]))
                tags = re.findall(r"<img\b[^>]*>", rendered.html)
                self.assertEqual(1, len(tags))
                self.assertIsNotNone(re.fullmatch(r'<img src="[^"]*" alt="[^"]*">', tags[0]))

    def test_straight_quote_in_image_target_is_escaped(self) -> None:
        # Link/image targets are protected from typographic quotes, so a straight
        # quote survives to the image substitution. The attribute must still be safe.
        # v1.1.7 made code spans literal, so this no longer uses a code span to
        # reach the attribute; it uses a target that keeps its exact characters.
        # This payload produced an injectable attribute on v1.1.5.
        rendered = render_markdown('![diagram](images/diagram.svg" onerror="alert(1))', lambda target: target)

        self.assertIn("&quot;", rendered.html)
        images = _collect_images(rendered.html)
        self.assertEqual(1, len(images))
        image = images[0]
        self.assertEqual({"src", "alt"}, set(image))
        self.assertNotIn("onerror", image)
        # Balanced parentheses belong to the target (v1.4.1), so the whole
        # payload stays one escaped src value.
        self.assertEqual('images/diagram.svg" onerror="alert(1)', image["src"])
        self.assertEqual("diagram", image["alt"])
        tags = re.findall(r"<img\b[^>]*>", rendered.html)
        self.assertEqual(1, len(tags))
        self.assertIsNotNone(re.fullmatch(r'<img src="[^"]*" alt="[^"]*">', tags[0]))

    def test_build_publishes_malicious_alt_safely_with_real_assets(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            docs = root / "docs"
            (docs / "images").mkdir(parents=True)
            (docs / "images" / "diagram.svg").write_text("<svg/>", encoding="utf-8")
            (docs / "index.md").write_text(
                "# Home\n\n"
                "![Normal diagram](images/diagram.svg)\n\n"
                "![Fish & chips <diagram>](images/diagram.svg)\n\n"
                '![x" onerror="alert(1)](images/diagram.svg)\n',
                encoding="utf-8",
            )
            (docs / "docsprout.json").write_text(json.dumps({"schema_version": 1, "project": {"name": "Demo"}}), encoding="utf-8")
            (docs / "layout.json").write_text(json.dumps({
                "schema_version": 1,
                "navigation": [{"title": "Docs", "pages": [{"title": "Home", "path": "index.md"}]}],
            }), encoding="utf-8")

            build_site(root=root, output=root / "site", release="dev")

            page = (root / "site" / "index.html").read_text(encoding="utf-8")
            images = _collect_images(page)
            content_images = [image for image in images if "content/images/diagram.svg" in image.get("src", "")]
            self.assertEqual(3, len(content_images))
            for image in content_images:
                with self.subTest(image=image):
                    self.assertEqual({"src", "alt"}, set(image))
                    self.assertNotIn("onerror", image)
                    self.assertNotIn("onclick", image)
            alts = sorted(image["alt"] for image in content_images)
            self.assertIn("Normal diagram", alts)
            self.assertIn("Fish & chips <diagram>", alts)
            self.assertTrue(any("onerror" in alt for alt in alts))
            self.assertIn('alt="Fish &amp; chips &lt;diagram&gt;"', page)
            self.assertTrue((root / "site" / "assets" / "content" / "images" / "diagram.svg").is_file())


class InlineCodeLiteralnessTests(unittest.TestCase):
    def test_image_syntax_inside_code_stays_literal(self) -> None:
        rendered = render_markdown("`![cat](images/cat.svg)`", lambda target: target)

        self.assertEqual(1, rendered.html.count("<code>"))
        self.assertEqual(1, rendered.html.count("</code>"))
        self.assertIn("<code>![cat](images/cat.svg)</code>", rendered.html)
        self.assertNotIn("<img", rendered.html)
        self.assertEqual([], _collect_images(rendered.html))

    def test_link_syntax_inside_code_stays_literal(self) -> None:
        rendered = render_markdown("`[Guide](guide.md)`", lambda target: target)

        self.assertEqual(1, rendered.html.count("<code>"))
        self.assertIn("<code>[Guide](guide.md)</code>", rendered.html)
        self.assertNotIn("<a href", rendered.html)

    def test_emphasis_syntax_inside_code_stays_literal(self) -> None:
        for source, literal in (("`**bold**`", "**bold**"), ("`*italic*`", "*italic*")):
            with self.subTest(source=source):
                rendered = render_markdown(source, lambda target: target)

                self.assertEqual(1, rendered.html.count("<code>"))
                self.assertIn(f"<code>{literal}</code>", rendered.html)
                self.assertNotIn("<strong>", rendered.html)
                self.assertNotIn("<em>", rendered.html)

    def test_strikethrough_syntax_inside_code_stays_literal(self) -> None:
        rendered = render_markdown("`~~deleted~~`", lambda target: target)

        self.assertEqual(1, rendered.html.count("<code>"))
        self.assertIn("<code>~~deleted~~</code>", rendered.html)
        self.assertNotIn("<del>", rendered.html)

    def test_math_syntax_inside_code_stays_literal(self) -> None:
        rendered = render_markdown("`$x^2$`", lambda target: target)

        self.assertEqual(1, rendered.html.count("<code>"))
        self.assertIn("<code>$x^2$</code>", rendered.html)
        self.assertNotIn("math-inline", rendered.html)
        self.assertNotIn("<span", rendered.html)

    def test_angle_brackets_are_escaped_inside_code(self) -> None:
        rendered = render_markdown("`<span>`", lambda target: target)

        self.assertEqual(1, rendered.html.count("<code>"))
        self.assertIn("<code>&lt;span&gt;</code>", rendered.html)
        self.assertNotIn("<span>", rendered.html)

    def test_typographic_characters_stay_exact_inside_code(self) -> None:
        for source, literal in (
            ("`--flag`", "--flag"),
            ("`don't`", "don't"),
            ('`"quoted"`', '"quoted"'),
        ):
            with self.subTest(source=source):
                rendered = render_markdown(source, lambda target: target)

                self.assertEqual(1, rendered.html.count("<code>"))
                self.assertIn(f"<code>{literal}</code>", rendered.html)
        # Curly quotes, en/em dashes and ellipsis must not leak into code.
        rendered = render_markdown("`--flag` `--` `...`", lambda target: target)
        self.assertNotIn("–", rendered.html)
        self.assertNotIn("—", rendered.html)
        self.assertNotIn("…", rendered.html)
        self.assertNotIn("’", rendered.html)
        self.assertNotIn("“", rendered.html)

    def test_mixed_inside_and_outside_code_renders_selectively(self) -> None:
        rendered = render_markdown(
            "**outside** `**inside**` [outside link](guide.md) `[inside link](guide.md)`",
            lambda target: target,
        )

        self.assertIn("<strong>outside</strong>", rendered.html)
        self.assertIn('<a href="guide.md">outside link</a>', rendered.html)
        self.assertIn("<code>**inside**</code>", rendered.html)
        self.assertIn("<code>[inside link](guide.md)</code>", rendered.html)
        self.assertEqual(2, rendered.html.count("<code>"))
        self.assertEqual(1, rendered.html.count("<strong>"))
        self.assertEqual(1, rendered.html.count("<a href"))


def _decoded_math_tex(output: str) -> list[str]:
    return [html.unescape(value) for value in re.findall(r'data-tex="([^"]*)"', output)]


class InlineMathLiteralnessTests(unittest.TestCase):
    def test_markdown_syntax_inside_math_stays_literal_tex(self) -> None:
        for source, tex in (
            ("$**x**$", "**x**"),
            ("$*x*$", "*x*"),
            ("$~~x~~$", "~~x~~"),
            ("$[x](missing.md)$", "[x](missing.md)"),
            ("$![x](missing.svg)$", "![x](missing.svg)"),
        ):
            with self.subTest(source=source):
                rendered = render_markdown(source, lambda target: target)

                self.assertEqual([tex], _decoded_math_tex(rendered.html))
                self.assertNotIn("<strong>", rendered.html)
                self.assertNotIn("<em>", rendered.html)
                self.assertNotIn("<del>", rendered.html)
                self.assertNotIn("<a href", rendered.html)
                self.assertNotIn("<img", rendered.html)

    def test_math_content_escapes_safely_without_typography(self) -> None:
        for source, tex in (
            ("$<tag>$", "<tag>"),
            ("$--flag$", "--flag"),
            ("$don't$", "don't"),
        ):
            with self.subTest(source=source):
                rendered = render_markdown(source, lambda target: target)

                self.assertEqual([tex], _decoded_math_tex(rendered.html))
        rendered = render_markdown("$--flag$ $don't$", lambda target: target)
        self.assertNotIn("–", rendered.html)
        self.assertNotIn("—", rendered.html)
        self.assertNotIn("’", rendered.html)
        self.assertNotIn("“", rendered.html)

    def test_math_does_not_invoke_link_resolver(self) -> None:
        def forbidden(target: str) -> str:
            raise AssertionError(f"resolver unexpectedly called for {target}")

        for source in ("$[Guide](missing.md)$", "$![Image](missing.svg)$"):
            with self.subTest(source=source):
                rendered = render_markdown(source, forbidden)

                self.assertIn("math-inline", rendered.html)
                self.assertNotIn("<a href", rendered.html)
                self.assertNotIn("<img", rendered.html)

    def test_mixed_outside_math_renders_while_inside_stays_tex(self) -> None:
        rendered = render_markdown(
            "**outside** $**inside**$ [outside](guide.md)",
            lambda target: target,
        )

        self.assertIn("<strong>outside</strong>", rendered.html)
        self.assertIn('<a href="guide.md">outside</a>', rendered.html)
        self.assertEqual(["**inside**"], _decoded_math_tex(rendered.html))
        self.assertEqual(1, rendered.html.count("<strong>"))
        self.assertEqual(1, rendered.html.count("<a href"))


class ProtectedResolverTests(unittest.TestCase):
    def test_resolver_never_called_inside_code_or_math(self) -> None:
        def forbidden(target: str) -> str:
            raise AssertionError(f"resolver unexpectedly called for {target}")

        for source in (
            "`[Guide](missing.md)`",
            "`![Image](missing.svg)`",
            "$[Guide](missing.md)$",
            "$![Image](missing.svg)$",
        ):
            with self.subTest(source=source):
                render_markdown(source, forbidden)

    def test_resolver_called_only_outside_protected_spans(self) -> None:
        seen: list[str] = []

        def recording(target: str) -> str:
            seen.append(target)
            return target

        rendered = render_markdown(
            "[Real](guide.md) `[Fake](missing.md)` $[math](also-missing.md)$",
            recording,
        )

        self.assertEqual(["guide.md"], seen)
        self.assertIn('<a href="guide.md">Real</a>', rendered.html)
        self.assertIn("<code>[Fake](missing.md)</code>", rendered.html)
        self.assertIn("math-inline", rendered.html)

    def test_code_and_math_together_stay_protected(self) -> None:
        def forbidden(target: str) -> str:
            raise AssertionError(f"resolver unexpectedly called for {target}")

        rendered = render_markdown("`[a](m1.md)` and $[b](m2.md)$", forbidden)

        self.assertIn("<code>[a](m1.md)</code>", rendered.html)
        self.assertEqual(["[b](m2.md)"], _decoded_math_tex(rendered.html))
        self.assertNotIn("<a href", rendered.html)
        self.assertNotIn("<img", rendered.html)


class ReaderFidelityTests(unittest.TestCase):
    """v1.4.1: common prose renders the way the author wrote it."""

    def render(self, source: str):
        return render_markdown(source, lambda target: target)

    def test_heading_keeps_a_trailing_hash_that_belongs_to_the_word(self) -> None:
        rendered = self.render("## Learn C#\n\n## Closed heading ##\n")
        self.assertEqual(["Learn C#", "Closed heading"], [text for _level, text, _id in rendered.headings])
        self.assertIn(">Learn C#</h2>", rendered.html)

    def test_titles_keep_underscores_while_anchors_stay_stable(self) -> None:
        rendered = self.render("# Use snake_case names\n\n## `my_func()` reference\n")
        self.assertEqual("Use snake_case names", rendered.title)
        self.assertEqual(
            [("Use snake_case names", "use-snakecase-names"), ("my_func() reference", "myfunc-reference")],
            [(text, identifier) for _level, text, identifier in rendered.headings],
        )
        self.assertIn("snake_case", rendered.text)

    def test_currency_amounts_are_not_math(self) -> None:
        rendered = self.render("It costs $5 and $10 today, or $x$ when inline.")
        self.assertIn("$5 and $10", rendered.html)
        self.assertEqual(1, rendered.html.count("math-inline"))

    def test_spaced_asterisks_stay_literal(self) -> None:
        rendered = self.render("Compute 2 * 3 * 4, then *emphasis* and **strong**.")
        self.assertIn("2 * 3 * 4", rendered.html)
        self.assertIn("<em>emphasis</em>", rendered.html)
        self.assertIn("<strong>strong</strong>", rendered.html)

    def test_link_targets_keep_balanced_parentheses(self) -> None:
        rendered = self.render("See [Pascal](https://en.wikipedia.org/wiki/Pascal_(programming_language)) (the language).")
        self.assertIn('href="https://en.wikipedia.org/wiki/Pascal_(programming_language)"', rendered.html)
        self.assertIn("</a> (the language).", rendered.html)

    def test_tilde_fences_are_code_and_close_only_on_their_marker(self) -> None:
        rendered = self.render("~~~text\n```\nliteral\n~~~\n")
        self.assertIn('<pre class="language-text"><code>```\nliteral</code></pre>', rendered.html)
        self.assertEqual(frozenset({0, 1, 2, 3}), rendered.code_lines)

    def test_fenced_code_inside_a_list_item_stays_in_the_item(self) -> None:
        source = "1. Install:\n\n   ```text\n   pip install x\n     indented\n   ```\n\n2. Run it.\n"
        rendered = self.render(source)
        self.assertIn('<li>Install:<pre class="language-text"><code>pip install x\n  indented</code></pre></li>', rendered.html)
        self.assertIn('<ol start="2"><li>Run it.</li></ol>', rendered.html)
        self.assertEqual(frozenset({2, 3, 4, 5}), rendered.code_lines)

    def test_fence_directly_under_a_list_item_is_not_item_text(self) -> None:
        rendered = self.render("- Run:\n  ```text\n  make\n  ```\n")
        self.assertIn('<li>Run:<pre class="language-text"><code>make</code></pre></li>', rendered.html)
