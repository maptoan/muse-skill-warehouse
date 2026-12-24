import hashlib, pathlib, sys, unittest
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "scripts"))
from citation_check import check, CitationError

SRC = [{"id": "s1", "title": "Nguồn giả", "locator": "trang 3",
        "text": "Doanh thu giả đạt 1.234 tỷ đồng năm 2026, tăng 12,5%."}]

def run(claims, sources=SRC):
    return check({"sources": sources, "claims": claims})

class T(unittest.TestCase):
    def status(self, claims, sources=SRC): return run(claims, sources)["claims"][0]["status"]
    def test_verified_number(self):
        self.assertEqual(self.status([{"id": "c1", "text": "Doanh thu 1.234 tỷ", "citation_ids": ["s1"]}]), "VERIFIED")
    def test_verified_quote(self):
        self.assertEqual(self.status([{"id": "c1", "text": "x", "citation_ids": ["s1"],
                                       "quote": "Doanh thu giả đạt"}]), "VERIFIED")
    def test_quote_case_ws_norm(self):
        self.assertEqual(self.status([{"id": "c1", "text": "x", "citation_ids": ["s1"],
                                       "quote": "doanh  thu   giả đạt"}]), "VERIFIED")
    def test_quote_mismatch(self):
        self.assertEqual(self.status([{"id": "c1", "text": "x", "citation_ids": ["s1"],
                                       "quote": "câu không hề có"}]), "MISMATCH")
    def test_number_mismatch(self):
        self.assertEqual(self.status([{"id": "c1", "text": "Doanh thu 9.999 tỷ", "citation_ids": ["s1"]}]), "MISMATCH")
    def test_percent_verified(self):
        self.assertEqual(self.status([{"id": "c1", "text": "tăng 12,5%", "citation_ids": ["s1"]}]), "VERIFIED")
    def test_no_citation_untraceable(self):
        self.assertEqual(self.status([{"id": "c1", "text": "khẳng định", "citation_ids": []}]), "UNTRACEABLE")
    def test_missing_source_untraceable(self):
        self.assertEqual(self.status([{"id": "c1", "text": "x", "citation_ids": ["ghost"]}]), "UNTRACEABLE")
    def test_numeric_no_citation(self):
        r = run([{"id": "c1", "text": "đạt 500 tỷ", "citation_ids": []}])
        self.assertEqual(r["claims"][0]["status"], "UNTRACEABLE")
        self.assertTrue(any("số" in x for x in r["claims"][0]["reasons"]))
    def test_source_no_text_unverifiable_quote(self):
        src = [{"id": "s1", "locator": "trang 1"}]
        self.assertEqual(self.status([{"id": "c1", "text": "x", "citation_ids": ["s1"], "quote": "abc"}], src), "UNVERIFIABLE")
    def test_source_no_text_unverifiable_number(self):
        src = [{"id": "s1", "locator": "trang 1"}]
        self.assertEqual(self.status([{"id": "c1", "text": "đạt 500", "citation_ids": ["s1"]}], src), "UNVERIFIABLE")
    def test_source_no_text_no_locator_warning(self):
        r = run([], [{"id": "s1"}])
        self.assertTrue(any(i["code"] == "SOURCE_NO_TEXT_NO_LOCATOR" for i in r["source_issues"]))
    def test_duplicate_source(self):
        r = run([], SRC + SRC)
        self.assertTrue(any(i["code"] == "DUPLICATE_SOURCE" for i in r["source_issues"]))
    def test_hash_ok(self):
        src = [{**SRC[0], "sha256": hashlib.sha256(SRC[0]["text"].encode()).hexdigest()}]
        self.assertEqual(run([], src)["source_issues"], [])
    def test_hash_mismatch(self):
        src = [{**SRC[0], "sha256": "0" * 64}]
        self.assertTrue(any(i["code"] == "HASH_MISMATCH" for i in run([], src)["source_issues"]))
    def test_summary_counts(self):
        r = run([{"id": "a", "text": "1.234", "citation_ids": ["s1"]},
                 {"id": "b", "text": "x", "citation_ids": []}])
        self.assertEqual(r["summary"]["VERIFIED"], 1); self.assertEqual(r["summary"]["UNTRACEABLE"], 1)
    def test_year_in_source(self):
        self.assertEqual(self.status([{"id": "c1", "text": "năm 2026", "citation_ids": ["s1"]}]), "VERIFIED")
    def test_year_not_in_source(self):
        self.assertEqual(self.status([{"id": "c1", "text": "năm 1999", "citation_ids": ["s1"]}]), "MISMATCH")
    def test_bad_input(self):
        with self.assertRaises(CitationError): check({"sources": {}, "claims": []})
    def test_claim_missing_id(self):
        with self.assertRaises(CitationError): run([{"text": "x"}])
    def test_multi_source_number_union(self):
        src = SRC + [{"id": "s2", "locator": "p1", "text": "lợi nhuận 77 tỷ"}]
        self.assertEqual(self.status([{"id": "c1", "text": "77 tỷ", "citation_ids": ["s1", "s2"]}], src), "VERIFIED")
    def test_diacritic_quote_strict(self):
        # bỏ dấu không được tính là trích nguyên văn khớp
        self.assertEqual(self.status([{"id": "c1", "text": "x", "citation_ids": ["s1"],
                                       "quote": "Doanh thu gia dat"}]), "MISMATCH")

if __name__ == "__main__":
    unittest.main()
