import tempfile
import unittest
from pathlib import Path

from docsprout.build import build_site
from docsprout.errors import DocSproutError


class ManualTests(unittest.TestCase):
    def test_self_contained_chapters_and_links(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            docs = root / "docs"
            (docs / "nested").mkdir(parents=True)
            (docs / "index.md").write_text("# Demo\n## Start\n[Go](nested/topic.md#start)\n", encoding="utf8")
            (docs / "nested/topic.md").write_text("# Topic\n## Start\n![Test](../test.png)\n[Again](#start)", encoding="utf8")
            (docs / "test.png").write_bytes(b"image")
            output = root / "site"
            build_site(root=root, output=output, release="1", manual=True)
            book = (output / "manual.html").read_text(encoding="utf8")
            self.assertIn('id="chapter-1-start"', book)
            self.assertEqual(2, book.count('href="#chapter-2-start"'))
            self.assertIn('id="chapter-2-start"', book)
            self.assertIn('src="data:image/png;base64,', book)
            self.assertNotIn('<script src=', book)
            self.assertIn('href="#chapter-2"', book)
            (docs / "manual.md").write_text("# User page", encoding="utf8")
            with self.assertRaisesRegex(DocSproutError, "manual.html"):
                build_site(root=root, output=output, release="2", manual=True)
            self.assertEqual(book, (output / "manual.html").read_text(encoding="utf8"))
