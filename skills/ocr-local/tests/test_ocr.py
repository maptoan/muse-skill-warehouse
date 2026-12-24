import pathlib, sys, unittest
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "scripts"))
from ocr_check import evaluate, cer_wer, extract_fields, OcrError

REF = "Hóa đơn giả ngày 12/03/2026 tổng 1.234.567 đ CCCD: 001234567890"

class T(unittest.TestCase):
    def test_identical_pass(self):
        r = evaluate(REF, REF)
        self.assertEqual(r["cer"], 0); self.assertEqual(r["verdict"], "PASS")
    def test_clean_small_error_gate(self):
        r = evaluate("mẫu sạch không lỗi nhiều ký tự ở đây nhé", "mẫu sạch không lỗi nhiều ký tự ở đây nhé")
        self.assertTrue(r["gate_cer_le_5pct"])
    def test_cer_high_fails_gate(self):
        r = cer_wer("abcdefghij", "xyz")
        self.assertGreater(r["cer"], 0.05); self.assertFalse(r["gate_cer_le_5pct"])
    def test_wer(self):
        self.assertAlmostEqual(cer_wer("một hai ba bốn", "một hai năm bốn")["wer"], 0.25)
    def test_money_mismatch_flagged(self):
        r = evaluate(REF, REF.replace("1.234.567", "1.234.568"))
        self.assertEqual(r["verdict"], "REVIEW")
        self.assertTrue(any(f["field"] == "money" for f in r["flags"]))
    def test_money_same_value_diff_format(self):
        r = evaluate("tổng 1.000.000 đ", "tổng 1000000 đ")
        self.assertTrue(r["sensitive_ok"])
    def test_date_mismatch_flagged(self):
        r = evaluate(REF, REF.replace("12/03/2026", "13/03/2026"))
        self.assertTrue(any(f["field"] == "dates" for f in r["flags"]))
    def test_invalid_date_flagged(self):
        r = evaluate("ngày 28/02/2026", "ngày 31/02/2026")
        self.assertTrue(any("không tồn tại" in f["message"] for f in r["flags"]))
    def test_id_mismatch_flagged(self):
        r = evaluate(REF, REF.replace("001234567890", "001234567891"))
        self.assertTrue(any(f["field"] == "ids" for f in r["flags"]))
    def test_id_confusable_flagged(self):
        r = evaluate("CCCD: 001234567890", "CCCD: OO1234567890")
        self.assertTrue(any("dễ nhầm" in f["message"] for f in r["flags"]))
    def test_missing_money_flagged(self):
        r = evaluate(REF, "Hóa đơn giả ngày 12/03/2026")
        self.assertFalse(r["sensitive_ok"])
    def test_extra_money_flagged(self):
        r = evaluate("không tiền", "thêm 500.000 đ")
        self.assertFalse(r["sensitive_ok"])
    def test_extract_money_vn_decimal(self):
        f = extract_fields("giá 1.234,56 đ")
        self.assertEqual(f["money"][0]["value"], 1234.56)
    def test_extract_money_usd(self):
        f = extract_fields("price 1,234.56 USD")
        self.assertEqual(f["money"][0]["value"], 1234.56)
    def test_extract_date_iso(self):
        self.assertEqual(extract_fields("01/02/2026")["dates"][0]["iso"], "2026-02-01")
    def test_bare_12digit_id(self):
        self.assertEqual(extract_fields("số 001234567890 hết")["ids"][0]["raw"], "001234567890")
    def test_empty_reference(self):
        with self.assertRaises(OcrError): evaluate("", "x")
    def test_oversize(self):
        with self.assertRaises(OcrError): evaluate("x" * 20001, "x")
    def test_diacritics_counted(self):
        # mất dấu là lỗi thật, không được chuẩn hoá bỏ qua
        self.assertGreater(cer_wer("tiếng việt", "tieng viet")["cer"], 0.05)
    def test_whitespace_normalized(self):
        self.assertEqual(cer_wer("a  b\nc", "a b c")["cer"], 0)
    def test_low_cer_but_sensitive_still_review(self):
        ref = REF + " " + "nội dung dài " * 20
        r = evaluate(ref, ref.replace("1.234.567", "9.234.567"))
        self.assertTrue(r["gate_cer_le_5pct"]); self.assertEqual(r["verdict"], "REVIEW")
    def test_no_fields_pass(self):
        self.assertEqual(evaluate("văn bản thường", "văn bản thường")["verdict"], "PASS")

if __name__ == "__main__":
    unittest.main()
