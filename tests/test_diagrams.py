import unittest
from xml.etree import ElementTree

from docsprout.errors import DocSproutError
from docsprout.markdown import render_markdown


class DiagramTests(unittest.TestCase):
    def test_diagram_has_escaped_labels_and_a_text_equivalent(self):
        source = "```diagram\nInput -> A & B | <script> -> Output\n```"
        result = render_markdown(source, str)
        self.assertNotIn("<script>", result.html)
        svg = ElementTree.fromstring(result.html).find("svg")
        self.assertEqual("img", svg.get("role"))
        self.assertIn("A & B", svg.get("aria-label"))
        self.assertEqual(4, len(svg.findall("rect")))
        self.assertEqual(4, len(svg.findall("polygon")))
        self.assertIn("Output", result.text)

    def test_bad_diagram_points_to_opening_fence(self):
        for body in ("", "A -> ", "A -> B || C", "only one", "A -> " + "x" * 65):
            with self.subTest(body=body), self.assertRaisesRegex(DocSproutError, "guide.md:3: diagram"):
                render_markdown("# Title\n\n```diagram\n" + body + "\n```", str, source_name="guide.md")
