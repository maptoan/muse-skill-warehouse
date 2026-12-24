import pathlib, sys, unittest
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "scripts"))
from presentation_builder import build_pptx, inspect_pptx, validate_outline, BuildError

GOOD = {"title": "Báo cáo giả", "slides": [
    {"title": "Mở đầu", "bullets": ["Ý một", "Ý hai"]},
    {"title": "Kết luận", "bullets": ["Việc tiếp theo"]}]}

class T(unittest.TestCase):
    def test_good_no_issues(self): self.assertEqual(validate_outline(GOOD), [])
    def test_build_inspect(self):
        info = inspect_pptx(build_pptx(GOOD))
        self.assertEqual(info["slide_count"], 2)
        self.assertIn("Mở đầu", info["slide_texts"][0])
    def test_no_external_rels(self):
        self.assertEqual(inspect_pptx(build_pptx(GOOD))["external_rels"], [])
    def test_deterministic(self): self.assertEqual(build_pptx(GOOD), build_pptx(GOOD))
    def test_xml_escape(self):
        d = {"title": "x", "slides": [{"title": "<script>&", "bullets": ["a<b"]}]}
        info = inspect_pptx(build_pptx(d))
        self.assertIn("<script>&", info["slide_texts"][0])
    def test_long_title_error(self):
        d = {"slides": [{"title": "x" * 61, "bullets": ["a"]}]}
        self.assertTrue(any(i["level"] == "error" for i in validate_outline(d)))
    def test_long_bullet_error(self):
        d = {"slides": [{"title": "t", "bullets": ["x" * 91]}]}
        self.assertTrue(any("tràn" in i["message"] for i in validate_outline(d)))
    def test_many_bullets_warning(self):
        d = {"slides": [{"title": "t", "bullets": ["a"] * 7}]}
        self.assertTrue(any(i["level"] == "warning" for i in validate_outline(d)))
    def test_slide_chars_error(self):
        d = {"slides": [{"title": "t", "bullets": ["x" * 90] * 7}]}
        self.assertTrue(any("tổng" in i["message"] for i in validate_outline(d)))
    def test_missing_title_error(self):
        d = {"slides": [{"title": "", "bullets": ["a"]}]}
        self.assertTrue(any(i["level"] == "error" for i in validate_outline(d)))
    def test_no_bullets_warning(self):
        d = {"slides": [{"title": "t", "bullets": []}]}
        self.assertTrue(any(i["level"] == "warning" for i in validate_outline(d)))
    def test_url_warning_no_hyperlink(self):
        d = {"slides": [{"title": "t", "bullets": ["xem https://example.invalid"]}]}
        self.assertTrue(any("URL" in i["message"] for i in validate_outline(d)))
        self.assertEqual(inspect_pptx(build_pptx(d))["external_rels"], [])
    def test_overflow_blocks_build(self):
        d = {"slides": [{"title": "x" * 61, "bullets": ["a"]}]}
        with self.assertRaises(BuildError): build_pptx(d)
    def test_allow_overflow(self):
        d = {"slides": [{"title": "x" * 61, "bullets": ["a"]}]}
        self.assertEqual(inspect_pptx(build_pptx(d, allow_overflow=True))["slide_count"], 1)
    def test_empty_slides(self):
        with self.assertRaises(BuildError): validate_outline({"slides": []})
    def test_too_many_slides(self):
        with self.assertRaises(BuildError):
            validate_outline({"slides": [{"title": "t", "bullets": []}] * 51})
    def test_too_many_bullets(self):
        with self.assertRaises(BuildError):
            validate_outline({"slides": [{"title": "t", "bullets": ["a"] * 11}]})
    def test_control_char(self):
        with self.assertRaises(BuildError):
            validate_outline({"slides": [{"title": "t\x01", "bullets": []}]})
    def test_not_dict(self):
        with self.assertRaises(BuildError): validate_outline([1, 2])
    def test_bullet_not_str(self):
        with self.assertRaises(BuildError):
            validate_outline({"slides": [{"title": "t", "bullets": [123]}]})
    def test_inspect_garbage(self):
        with self.assertRaises(BuildError): inspect_pptx("không phải zip".encode())
    def test_parts_present(self):
        parts = inspect_pptx(build_pptx(GOOD))["parts"]
        for p in ("[Content_Types].xml", "ppt/presentation.xml", "ppt/theme/theme1.xml",
                  "ppt/slides/slide1.xml", "ppt/slides/slide2.xml"):
            self.assertIn(p, parts)
    def test_vietnamese_text(self):
        d = {"slides": [{"title": "Tiếng Việt có dấu", "bullets": ["Nội dung giả"]}]}
        self.assertIn("Tiếng Việt có dấu", inspect_pptx(build_pptx(d))["slide_texts"][0])

if __name__ == "__main__":
    unittest.main()
