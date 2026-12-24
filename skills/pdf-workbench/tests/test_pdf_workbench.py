import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import pdf_workbench as pw  # noqa: E402


def clean():
    return {"document": {"title": "Mẫu giả", "language": "vi", "page_count": 2},
            "pages": [{"page": 1, "text": "Nội dung trang một đủ dài để kiểm tra cấu trúc."},
                      {"page": 2, "text": "Nội dung trang hai đủ dài để kiểm tra cấu trúc."}],
            "form_fields": []}


def codes(data):
    return {c for _, c, _ in pw.check(data)[0]}


class TestPdfWorkbench(unittest.TestCase):
    def test_clean_no_findings(self):
        self.assertEqual(pw.check(clean())[0], [])

    def test_javascript_blocked(self):
        d = clean(); d["document"]["has_javascript"] = True
        self.assertIn("HAS_JAVASCRIPT", codes(d))
        self.assertTrue(pw.verdict(pw.check(d)[0]).startswith("DỪNG"))

    def test_attachment_blocked(self):
        d = clean(); d["document"]["has_attachments"] = True
        self.assertIn("HAS_ATTACHMENTS", codes(d))

    def test_missing_title_language(self):
        d = clean(); d["document"] = {}
        self.assertTrue({"NO_TITLE", "NO_LANGUAGE"} <= codes(d))

    def test_page_count_mismatch(self):
        d = clean(); d["document"]["page_count"] = 9
        self.assertIn("PAGE_COUNT_MISMATCH", codes(d))

    def test_duplicate_and_missing_page(self):
        d = clean(); d["pages"][1]["page"] = 1
        self.assertTrue({"DUPLICATE_PAGE", "PAGE_ORDER"} <= codes(d))
        d = clean(); d["pages"][1]["page"] = 4; d["document"]["page_count"] = 2
        self.assertIn("MISSING_PAGES", codes(d))

    def test_empty_page_warns(self):
        d = clean(); d["pages"][0]["text"] = "  "
        self.assertIn("EMPTY_OR_SCANNED_PAGE", codes(d))

    def test_overflow_alt_heading_table(self):
        d = clean()
        d["pages"][0].update({"overflow": True, "images_without_alt": 1, "headings": [1],
                              "tables": 1, "table_header_missing": True})
        d["pages"][1]["headings"] = [3]
        self.assertTrue({"LAYOUT_OVERFLOW", "IMAGE_NO_ALT", "HEADING_SKIP", "TABLE_NO_HEADER"} <= codes(d))

    def test_form_rules(self):
        d = clean()
        d["form_fields"] = [{"name": "email", "required": True, "page": 9, "value_present": False},
                            {"name": "email", "required": False, "page": 1, "value_present": True},
                            {"name": "", "required": False, "page": 1, "value_present": True}]
        self.assertTrue({"FIELD_REQUIRED_EMPTY", "FIELD_DUPLICATE", "FIELD_NO_NAME",
                         "FIELD_PAGE_OUT_OF_RANGE"} <= codes(d))

    def test_secret_not_echoed(self):
        d = clean(); d["document"]["password"] = "GIA-TRI-BI-MAT-GIA"
        findings, stats = pw.check(d)
        report = pw.render(d, findings, stats)
        self.assertIn("SECRET_FIELD", codes(d))
        self.assertNotIn("GIA-TRI-BI-MAT-GIA", report)

    def test_markdown_injection_escaped(self):
        d = clean(); d["document"]["title"] = "[bấm](http://x.example) <script>"
        findings, stats = pw.check(d)
        report = pw.render(d, findings, stats)
        self.assertNotIn("[bấm](http://x.example)", report)
        self.assertNotIn("<script>", report)

    def test_text_input_pages(self):
        data = pw.parse_text_input("Trang một có nội dung đủ dài để kiểm.\n--- PAGE 2 ---\nTrang hai có nội dung đủ dài để kiểm.")
        self.assertEqual(len(data["pages"]), 2)
        self.assertIn("NO_TITLE", codes(data))

    def test_no_pages_blocked(self):
        self.assertIn("NO_PAGES", codes({"document": {}, "pages": [], "form_fields": []}))

    def test_cli_refuses_pdf_binary_and_overwrite(self):
        with tempfile.TemporaryDirectory() as td:
            td = Path(td)
            fake_pdf = td / "x.pdf"; fake_pdf.write_bytes(b"%PDF-1.7 fake")
            out = td / "r.md"
            r = subprocess.run([sys.executable, str(ROOT / "scripts/pdf_workbench.py"),
                                str(fake_pdf), "--out", str(out)], capture_output=True, text=True)
            self.assertEqual(r.returncode, 2)
            self.assertFalse(out.exists())
            src = td / "in.json"; src.write_text(json.dumps(clean()), encoding="utf-8")
            r = subprocess.run([sys.executable, str(ROOT / "scripts/pdf_workbench.py"),
                                str(src), "--out", str(out)], capture_output=True, text=True)
            self.assertEqual(r.returncode, 0, r.stderr)
            r2 = subprocess.run([sys.executable, str(ROOT / "scripts/pdf_workbench.py"),
                                 str(src), "--out", str(out)], capture_output=True, text=True)
            self.assertEqual(r2.returncode, 2)
            r3 = subprocess.run([sys.executable, str(ROOT / "scripts/pdf_workbench.py"),
                                 str(src), "--out", str(src), "--force"], capture_output=True, text=True)
            self.assertEqual(r3.returncode, 2)

    def test_cli_fail_on_block(self):
        with tempfile.TemporaryDirectory() as td:
            td = Path(td)
            d = clean(); d["document"]["has_javascript"] = True
            src = td / "in.json"; src.write_text(json.dumps(d), encoding="utf-8")
            r = subprocess.run([sys.executable, str(ROOT / "scripts/pdf_workbench.py"), str(src),
                                "--out", str(td / "r.md"), "--fail-on-block"],
                               capture_output=True, text=True)
            self.assertEqual(r.returncode, 1)

    def test_oversize_rejected(self):
        with tempfile.TemporaryDirectory() as td:
            p = Path(td) / "big.txt"; p.write_bytes(b"x" * (pw.MAX_INPUT_BYTES + 1))
            with self.assertRaises(ValueError):
                pw.load_input(p)

    def test_examples(self):
        good = pw.load_input(ROOT / "examples/trich-xuat-mau.json")
        self.assertEqual(pw.check(good)[0], [])
        bad = pw.load_input(ROOT / "examples/trich-xuat-co-loi.json")
        bad_codes = codes(bad)
        self.assertTrue({"HAS_JAVASCRIPT", "HAS_ATTACHMENTS", "DUPLICATE_PAGE"} <= bad_codes)
        self.assertGreaterEqual(len(bad_codes), 10)


if __name__ == "__main__":
    unittest.main()
