import subprocess
import sys
import tempfile
import unittest
from decimal import Decimal
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import financial_check as fc  # noqa: E402

HEADER = "code,item,period,value,unit,source_page,source_table\n"


def rows_from(text):
    with tempfile.TemporaryDirectory() as td:
        p = Path(td) / "in.csv"
        p.write_text(HEADER + text, encoding="utf-8")
        return fc.load_rows(p)


def codes(rows, **kw):
    return {c for _, c, _ in fc.check(rows, **kw)[0]}


class TestParseNumber(unittest.TestCase):
    def test_formats(self):
        cases = {"1234.56": "1234.56", "1,234.56": "1234.56", "1.234,56": "1234.56",
                 "12,5": "12.5", "(1.234)": "-1234", "-50": "-50", "12%": "12",
                 "1,234,567": "1234567", "1.234.567": "1234567"}
        for raw, expected in cases.items():
            self.assertEqual(fc.parse_number(raw), Decimal(expected), raw)

    def test_bad_numbers(self):
        for raw in ["", "abc", "=SUM(A1:A2)", "1a2", "--5"]:
            self.assertIsNone(fc.parse_number(raw), raw)


class TestFinancialCheck(unittest.TestCase):
    def test_clean_example(self):
        rows = fc.load_rows(ROOT / "examples/so-lieu-mau.csv")
        findings, variances, ratios, _, _ = fc.check(rows)
        self.assertEqual(findings, [])
        self.assertTrue(variances and ratios)

    def test_planted_example(self):
        rows = fc.load_rows(ROOT / "examples/so-lieu-co-loi.csv")
        got = codes(rows)
        self.assertTrue({"DUPLICATE_ROW", "BALANCE_IDENTITY", "MISSING_SOURCE",
                         "UNIT_MISMATCH", "ZERO_DENOMINATOR", "LARGE_VARIANCE"} <= got)

    def test_balance_identity_tolerance(self):
        ok = rows_from("total_assets,A,2025,1000,u,1,T\ntotal_liabilities,B,2025,400,u,1,T\nequity,C,2025,601,u,1,T\n")
        self.assertNotIn("BALANCE_IDENTITY", codes(ok))  # lệch 0,1% trong dung sai
        bad = rows_from("total_assets,A,2025,1000,u,1,T\ntotal_liabilities,B,2025,400,u,1,T\nequity,C,2025,500,u,1,T\n")
        self.assertIn("BALANCE_IDENTITY", codes(bad))

    def test_gross_identity(self):
        rows = rows_from("revenue,R,2025,1000,u,1,T\ncogs,C,2025,600,u,1,T\ngross_profit,G,2025,300,u,1,T\n")
        self.assertIn("GROSS_IDENTITY", codes(rows))

    def test_variance_threshold_boundary(self):
        text = "revenue,R,2024,1000,u,1,T\nrevenue,R,2025,1100,u,1,T\n"
        self.assertIn("LARGE_VARIANCE", codes(rows_from(text)))  # đúng 10% thì gắn cờ
        text2 = "revenue,R,2024,1000,u,1,T\nrevenue,R,2025,1099,u,1,T\n"
        self.assertNotIn("LARGE_VARIANCE", codes(rows_from(text2)))

    def test_from_zero_and_negative_base(self):
        rows = rows_from("revenue,R,2024,0,u,1,T\nrevenue,R,2025,100,u,1,T\n")
        self.assertIn("FROM_ZERO", codes(rows))
        rows = rows_from("net_income,N,2024,-100,u,1,T\nnet_income,N,2025,100,u,1,T\n")
        _, variances, _, _, _ = fc.check(rows)
        self.assertEqual(variances[0][6], Decimal("200"))

    def test_missing_source_unit_duplicate_bad(self):
        rows = rows_from("revenue,R,2025,abc,,,\nrevenue,R,2025,100,u,1,T\nrevenue,R,2025,100,u,1,T\n")
        self.assertTrue({"BAD_NUMBER", "DUPLICATE_ROW"} <= codes(rows))
        rows = rows_from("revenue,R,2025,100,,,\n")
        self.assertTrue({"MISSING_UNIT", "MISSING_SOURCE"} <= codes(rows))

    def test_formula_like_value_not_computed(self):
        rows = rows_from('revenue,R,2025,"=SUM(A1:A2)",u,1,T\n')
        self.assertIn("FORMULA_LIKE_VALUE", codes(rows))

    def test_ratios_values(self):
        rows = fc.load_rows(ROOT / "examples/so-lieu-mau.csv")
        _, _, ratios, _, _ = fc.check(rows)
        by_name = {n: r for n, _, r, _ in ratios}
        current = [r for n, r in by_name.items() if n.startswith("Thanh toán")][0]
        self.assertEqual(current, Decimal("2"))

    def test_markdown_injection_escaped(self):
        rows = rows_from("revenue,[x](http://e.example),2025,100,u,1,T\n")
        findings, variances, ratios, questions, periods = fc.check(rows)
        report = fc.render(rows, findings, variances, ratios, questions, periods)
        self.assertNotIn("[x](http://e.example)", report)
        self.assertIn("không phải kết luận kiểm toán", report)
        self.assertIn("không phải khuyến nghị đầu tư", report)

    def test_missing_column_rejected(self):
        with tempfile.TemporaryDirectory() as td:
            p = Path(td) / "x.csv"; p.write_text("code,value\nrevenue,1\n", encoding="utf-8")
            with self.assertRaises(ValueError):
                fc.load_rows(p)

    def test_cli_overwrite_and_fail_on_block(self):
        with tempfile.TemporaryDirectory() as td:
            td = Path(td)
            src = ROOT / "examples/so-lieu-co-loi.csv"
            out = td / "r.md"
            r = subprocess.run([sys.executable, str(ROOT / "scripts/financial_check.py"), str(src),
                                "--out", str(out), "--fail-on-block"], capture_output=True, text=True)
            self.assertEqual(r.returncode, 1, r.stderr)
            r2 = subprocess.run([sys.executable, str(ROOT / "scripts/financial_check.py"), str(src),
                                 "--out", str(out)], capture_output=True, text=True)
            self.assertEqual(r2.returncode, 2)
            r3 = subprocess.run([sys.executable, str(ROOT / "scripts/financial_check.py"), str(src),
                                 "--out", str(src), "--force"], capture_output=True, text=True)
            self.assertEqual(r3.returncode, 2)

    def test_oversize_rejected(self):
        with tempfile.TemporaryDirectory() as td:
            p = Path(td) / "big.csv"; p.write_bytes(b"x" * (fc.MAX_INPUT_BYTES + 1))
            with self.assertRaises(ValueError):
                fc.load_rows(p)


if __name__ == "__main__":
    unittest.main()
