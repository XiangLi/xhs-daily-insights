import json
from pathlib import Path
import re
import sys
from tempfile import TemporaryDirectory
import unittest

from openpyxl import load_workbook

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / ".agents" / "skills" / "xhs-daily-insights"
sys.path.insert(0, str(SKILL / "scripts"))
import report


class Reporting(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.out = Path(tmp.name) / "daily"
        self.batch = json.loads((ROOT / "examples/sample.json").read_text("utf8"))
        self.rows = self.batch["records"]

    def test_matched_outputs(self):
        result = report.generate(self.batch, self.out)
        md = next(self.out.glob("*.md")).read_text("utf8")
        self.assertEqual(sum(line.startswith("| ") for line in md.splitlines()), 14)
        self.assertIn("25.0%", md)
        book = load_workbook(next(self.out.glob("*.xlsx")))
        self.assertEqual(book.worksheets[1].max_row, 13)
        html = next(self.out.glob("*.html")).read_text("utf8")
        embedded = json.loads(html.split('id="payload">')[1].split("</script>")[0])[0]
        self.assertEqual(embedded, result)
        self.assertEqual(len(set(r["post_id"] for r in embedded["records"])), 6)
        self.assertEqual(sum(r["review"] for r in embedded["records"]), 1)
        self.assertEqual([r["text"] for r in embedded["records"]],
                         [cell.value for cell in book.worksheets[1]["E"][1:]])
        book.close()

    def test_english_new_domain(self):
        doc = (SKILL / "references/data.md").read_text("utf8")
        sample = json.loads(re.search(r'```json\n(.*?)\n```', doc, re.S)[1])
        data = report.generate(sample, self.out, "en", ("md", "html"))
        self.assertEqual([r["subject"] for r in data["records"]], ["桌面版", "移动版"])
        self.assertIn("Positive", next(self.out.glob("*.md")).read_text("utf8"))
        self.assertFalse(list(self.out.glob("*.xlsx")))

    def test_dedup_within_post(self):
        self.rows += [self.rows[0], self.rows[1], dict(self.rows[1], post_id="additional")]
        data = report.normalize(self.batch)
        self.assertEqual((data["removed"], len(data["records"])), (2, 13))

    def test_conflict(self):
        self.rows.append(dict(self.rows[0], sentiment="positive"))
        with self.assertRaises(ValueError):
            report.generate(self.batch, self.out)
        self.assertFalse(self.out.exists())

    def test_empty(self):
        self.rows.clear()
        data = report.generate(self.batch, self.out)
        self.assertEqual(dict(report.overview(data, "en"))["Source posts"], 0)
        self.assertNotIn("NaN", next(self.out.glob("*.html")).read_text("utf8"))

    def test_preserve_files(self):
        self.out.mkdir()
        with self.assertRaises(FileExistsError):
            report.generate(self.batch, self.out)

    def test_mixed_dates(self):
        self.rows[1]["date"] = "2026-04-01"
        with self.assertRaises(ValueError):
            report.normalize(self.batch)

    def test_optional_links(self):
        link = "https://www.xiaohongshu.com/explore/sample"
        self.rows[0]["url"] = link + "?tracking=demo#section"
        self.assertEqual(report.normalize(self.batch)["records"][0]["url"], link)
        self.rows[1]["url"] = link + "2"
        with self.assertRaises(ValueError):
            report.normalize(self.batch)
        with self.assertRaises(ValueError):
            report.source("https://example.org/explore/sample")

    def test_untrusted_text_as_data(self):
        self.rows[0]["text"] = "=1+2"
        self.rows[1]["text"] = "</script><b>A | B</b>"
        report.generate(self.batch, self.out)
        book = load_workbook(next(self.out.glob("*.xlsx")))
        self.assertEqual(book.worksheets[1]["E2"].data_type, "s")
        book.close()
        self.assertNotIn("</script><b>", next(self.out.glob("*.html")).read_text("utf8"))
        self.assertIn(r"A \| B", next(self.out.glob("*.md")).read_text("utf8"))

    def test_invalid_label(self):
        self.rows[0]["sentiment"] = "unknown"
        with self.assertRaises(ValueError):
            report.normalize(self.batch)


if __name__ == "__main__":
    unittest.main()
