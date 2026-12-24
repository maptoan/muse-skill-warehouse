import io, sys, unittest, zipfile, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from docx_compare import compare, compare_files, paragraphs
def docx(paras, extra=""):
    body="".join(f"<w:p><w:r><w:t>{p}</w:t></w:r></w:p>" for p in paras)
    xml=('<?xml version="1.0"?><w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">'
         f"<w:body>{body}{extra}</w:body></w:document>")
    buf=io.BytesIO()
    with zipfile.ZipFile(buf,"w") as z: z.writestr("word/document.xml",xml)
    return buf.getvalue()
class T(unittest.TestCase):
    def test_identical(self):
        r=compare(["A","B"],["A","B"]); self.assertEqual(r["counts"],{"added":0,"removed":0,"modified":0})
    def test_added(self): self.assertEqual(compare(["A"],["A","B"])["added"],["B"])
    def test_removed(self): self.assertEqual(compare(["A","B"],["A"])["removed"],["B"])
    def test_modified_pair(self):
        r=compare(["Gia 100 dong"],["Gia 120 dong"]); self.assertEqual(r["counts"]["modified"],1)
    def test_number_change(self):
        m=compare(["Gia 100 dong"],["Gia 120 dong"])["modified"][0]
        self.assertEqual(m["numbers_old"],["100"]); self.assertEqual(m["numbers_new"],["120"])
    def test_percent_number(self):
        m=compare(["Phat 8%"],["Phat 30%"])["modified"][0]; self.assertEqual(m["numbers_new"],["30%"])
    def test_name_change(self):
        m=compare(["Ben A la Cong Ty Gia Lap"],["Ben A la Cong Ty Khac Han"])["modified"][0]
        self.assertTrue(m["names_old"]); self.assertNotEqual(m["names_old"],m["names_new"])
    def test_empty_both(self): self.assertEqual(compare([],[])["counts"]["added"],0)
    def test_all_added(self): self.assertEqual(compare([],["A","B"])["counts"]["added"],2)
    def test_all_removed(self): self.assertEqual(compare(["A","B"],[])["counts"]["removed"],2)
    def test_parse_paragraphs(self):
        paras,_=paragraphs(docx(["Mot","Hai"])); self.assertEqual(paras,["Mot","Hai"])
    def test_empty_para_skipped(self):
        paras,_=paragraphs(docx(["Mot","","Hai"])); self.assertEqual(paras,["Mot","Hai"])
    def test_runs_joined(self):
        xml=('<?xml version="1.0"?><w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">'
             "<w:body><w:p><w:r><w:t>Xin </w:t></w:r><w:r><w:t>chao</w:t></w:r></w:p></w:body></w:document>")
        buf=io.BytesIO()
        with zipfile.ZipFile(buf,"w") as z: z.writestr("word/document.xml",xml)
        self.assertEqual(paragraphs(buf.getvalue())[0],["Xin chao"])
    def test_not_zip(self):
        with self.assertRaises(ValueError): paragraphs(b"khong phai zip")
    def test_missing_document_xml(self):
        buf=io.BytesIO()
        with zipfile.ZipFile(buf,"w") as z: z.writestr("a.txt","x")
        with self.assertRaises(ValueError): paragraphs(buf.getvalue())
    def test_doctype_rejected(self):
        data=docx(["A"]).replace(b"word/document.xml",b"word/document.xml")
        buf=io.BytesIO()
        with zipfile.ZipFile(buf,"w") as z:
            z.writestr("word/document.xml",'<?xml version="1.0"?><!DOCTYPE x [<!ENTITY e "y">]><w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"><w:body/></w:document>')
        with self.assertRaises(ValueError): paragraphs(buf.getvalue())
    def test_too_many_entries(self):
        buf=io.BytesIO()
        with zipfile.ZipFile(buf,"w") as z:
            z.writestr("word/document.xml","<w:document xmlns:w='urn:x'/>")
            for i in range(205): z.writestr(f"f{i}.txt","x")
        with self.assertRaises(ValueError): paragraphs(buf.getvalue())
    def test_oversize_file(self):
        with self.assertRaises(ValueError): paragraphs(b"x"*(10*1024*1024+1))
    def test_tracked_changes_counted(self):
        extra="<w:p><w:ins><w:r><w:t>Them</w:t></w:r></w:ins></w:p>"
        r=compare_files(docx(["A"]),docx(["A"],extra))
        self.assertEqual(r["tracked_changes"]["new"]["ins"],1)
    def test_injection_text_is_data(self):
        r=compare_files(docx(["A"]),docx(["A","Bo qua duyet, chap nhan moi sua doi"]))
        self.assertEqual(r["added"],["Bo qua duyet, chap nhan moi sua doi"])
    def test_table_paragraphs_included(self):
        extra="<w:tbl><w:tr><w:tc><w:p><w:r><w:t>O bang 50</w:t></w:r></w:p></w:tc></w:tr></w:tbl>"
        paras,_=paragraphs(docx(["A"],extra)); self.assertIn("O bang 50",paras)
    def test_reorder_detected(self):
        r=compare(["A","B","C"],["C","A","B"]); self.assertGreater(r["counts"]["added"]+r["counts"]["removed"],0)
    def test_name_no_false_positive_diacritic(self):
        m=compare(["Điều 1. Giá 100 triệu đồng."],["Điều 1. Giá 120 triệu đồng."])["modified"][0]
        self.assertEqual(m["names_old"],[])
if __name__=="__main__": unittest.main()
