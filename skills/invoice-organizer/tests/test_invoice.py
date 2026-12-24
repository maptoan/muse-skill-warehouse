import importlib.util, os, tempfile, unittest
P=os.path.join(os.path.dirname(__file__),"..","scripts","invoice.py")
spec=importlib.util.spec_from_file_location("invoice",P); m=importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
TXT="Nha cung cap: Cong ty Dien luc Gia\nSo hoa don: HD-FAKE-001\nNgay: 15/12/2026\nTong thanh tien: 1.250.000 VND"
class T(unittest.TestCase):
    def test_amount(self): self.assertEqual(m.parse_amount(TXT),1250000)
    def test_date_dmy(self): self.assertEqual(m.parse_date(TXT),"2026-12-15")
    def test_date_iso(self): self.assertEqual(m.parse_date("2026-01-02"),"2026-01-02")
    def test_date_invalid(self): self.assertIsNone(m.parse_date("45/13/2026"))
    def test_vendor(self): self.assertIn("Dien luc",m.parse_vendor(TXT))
    def test_number(self): self.assertEqual(m.parse_number(TXT),"HD-FAKE-001")
    def test_category_electric(self): self.assertEqual(m.categorize(TXT),"dien-nuoc")
    def test_category_taxi(self): self.assertEqual(m.categorize("cuoc taxi gia"),"di-chuyen")
    def test_category_other(self): self.assertEqual(m.categorize("xyz"),"khac")
    def test_propose_name(self): self.assertTrue(m.propose(TXT)["proposed_name"].startswith("2026-12-15_"))
    def test_propose_only(self): self.assertEqual(m.propose(TXT)["action"],"PROPOSAL_ONLY")
    def test_needs_approval(self): self.assertTrue(m.propose(TXT)["needs_approval_before_rename"])
    def test_missing_flags(self):
        f=m.propose("khong co gi")["flags"]; self.assertIn("thieu-ngay",f); self.assertIn("thieu-so-tien",f)
    def test_no_rename_side_effect(self):
        with tempfile.TemporaryDirectory() as d:
            p=os.path.join(d,"goc.txt"); open(p,"w").write(TXT); m.propose(TXT)
            self.assertEqual(os.listdir(d),["goc.txt"])
    def test_adversarial_path_traversal_vendor(self):
        n=m.propose("Nha cung cap: ../../etc/passwd\nNgay 01/01/2026 Tong: 100.000 VND")["proposed_name"]
        self.assertNotIn("/",n); self.assertNotIn("..",n)
    def test_adversarial_ext_injection(self):
        self.assertTrue(m.propose(TXT,ext=".pdf;rm")["proposed_name"].endswith(".pdf"))
    def test_amount_comma(self): self.assertEqual(m.parse_amount("Tong: 2,500,000 VND"),2500000)
    def test_amount_missing(self): self.assertIsNone(m.parse_amount("khong tien"))
    def test_csv_duplicates(self):
        with tempfile.NamedTemporaryFile("w",suffix=".csv",delete=False) as f:
            f.write("vendor,date,amount,note\nTaxi Gia,2026-12-01,150000,so hoa don HD-FAKE-9 taxi\nTaxi Gia,2026-12-01,150000,so hoa don HD-FAKE-9 taxi\n"); p=f.name
        out=m.propose_csv(p); self.assertIn("trung-lap-nghi-van",out[1]["flags"])
    def test_slug_viet(self): self.assertEqual(m.slug("Điện Lực Hà Nội"),"dien-luc-ha-noi")
    def test_empty_text(self): self.assertEqual(m.propose("")["category"],"khac")
    def test_amount_in_name(self): self.assertIn("1250000",m.propose(TXT)["proposed_name"])
if __name__=="__main__": unittest.main()
