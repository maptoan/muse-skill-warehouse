import hashlib, io, pathlib, sys, unittest, zipfile
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "scripts"))
from markitdown_local import convert, ConvertError, MAX_INPUT

def docx(parts):
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w") as z:
        for k, v in parts.items():
            z.writestr(k, v)
    return buf.getvalue()

DOC = ('<?xml version="1.0"?><w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">'
       '<w:body><w:p><w:pPr><w:pStyle w:val="Heading1"/></w:pPr><w:r><w:t>Tiêu đề giả</w:t></w:r></w:p>'
       '<w:p><w:r><w:t>Nội dung giả.</w:t></w:r></w:p>'
       '<w:tbl><w:tr><w:tc><w:p><w:r><w:t>A</w:t></w:r></w:p></w:tc>'
       '<w:tc><w:p><w:r><w:t>B</w:t></w:r></w:p></w:tc></w:tr></w:tbl></w:body></w:document>')

class T(unittest.TestCase):
    def test_txt(self): self.assertIn("xin chào", convert("a.txt", "xin chào".encode())["markdown"])
    def test_provenance(self):
        r = convert("a.txt", b"abc")
        self.assertEqual(r["provenance"]["sha256"], hashlib.sha256(b"abc").hexdigest())
        self.assertEqual(r["provenance"]["bytes"], 3)
    def test_html_heading_para(self):
        md = convert("a.html", b"<h1>T</h1><p>hi <strong>bold</strong></p>")["markdown"]
        self.assertIn("# T", md); self.assertIn("**bold**", md)
    def test_html_script_dropped(self):
        r = convert("a.html", b"<p>ok</p><script>alert(1)</script>")
        self.assertNotIn("alert", r["markdown"]); self.assertTrue(r["warnings"])
    def test_html_onclick_warned(self):
        r = convert("a.html", b'<p onclick="x()">hi</p>')
        self.assertTrue(any("handler" in w for w in r["warnings"]))
    def test_html_javascript_href_stripped(self):
        r = convert("a.html", '<a href="javascript:alert(1)">bấm</a>'.encode())
        self.assertNotIn("javascript:", r["markdown"])
    def test_html_good_link(self):
        self.assertIn("[x](https://example.invalid)", convert("a.html", b'<a href="https://example.invalid">x</a>')["markdown"])
    def test_html_img_alt_loss(self):
        r = convert("a.html", '<img src="https://example.invalid/a.png" alt="mô tả">'.encode())
        self.assertIn("mô tả", r["markdown"]); self.assertTrue(any("ảnh" in w for w in r["warnings"]))
    def test_html_table(self):
        md = convert("a.html", b"<table><tr><td>1</td><td>2</td></tr></table>")["markdown"]
        self.assertIn("| 1 | 2 |", md)
    def test_html_iframe_dropped(self):
        r = convert("a.html", b'<iframe src="https://example.invalid"></iframe><p>ok</p>')
        self.assertNotIn("example.invalid", r["markdown"])
    def test_csv_table(self):
        md = convert("a.csv", "a,b\n1,2\n".encode())["markdown"]
        self.assertIn("| a | b |", md); self.assertIn("| --- | --- |", md)
    def test_csv_formula_neutralized(self):
        r = convert("a.csv", "a\n=cmd|' /C calc'!A0\n".encode())
        self.assertIn("'=cmd", r["markdown"]); self.assertTrue(r["warnings"])
    def test_csv_ragged(self):
        r = convert("a.csv", b"a,b,c\n1,2\n"); self.assertTrue(any("lệch" in w for w in r["warnings"]))
    def test_csv_pipe_escaped(self):
        self.assertIn("x\\|y", convert("a.csv", b"a\nx|y\n")["markdown"])
    def test_json_list_table(self):
        md = convert("a.json", b'[{"a":1},{"a":2,"b":3}]')["markdown"]
        self.assertIn("| a | b |", md)
    def test_json_scalar_codeblock(self):
        self.assertIn("```json", convert("a.json", b'{"a":1}')["markdown"])
    def test_json_broken(self):
        with self.assertRaises(ConvertError): convert("a.json", "{hỏng".encode())
    def test_json_deep(self):
        deep = "[" * 40 + "]" * 40
        with self.assertRaises(ConvertError): convert("a.json", deep.encode())
    def test_docx_basic(self):
        r = convert("a.docx", docx({"word/document.xml": DOC}))
        self.assertIn("# Tiêu đề giả", r["markdown"]); self.assertIn("| A | B |", r["markdown"])
    def test_docx_macro_warned_not_run(self):
        r = convert("a.docx", docx({"word/document.xml": DOC, "word/vbaProject.bin": b"MZfake"}))
        self.assertTrue(any("macro" in w for w in r["warnings"]))
    def test_docx_xxe_rejected(self):
        evil = '<?xml version="1.0"?><!DOCTYPE x [<!ENTITY e SYSTEM "file:///etc/passwd">]>' + DOC.split("?>", 1)[1]
        with self.assertRaises(ConvertError): convert("a.docx", docx({"word/document.xml": evil}))
    def test_docx_missing_document(self):
        with self.assertRaises(ConvertError): convert("a.docx", docx({"word/styles.xml": "<x/>"}))
    def test_docx_not_zip(self):
        with self.assertRaises(ConvertError): convert("a.docx", "không phải zip".encode())
    def test_docx_external_rel_warned(self):
        rels = ('<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
                '<Relationship Id="r1" Type="x" Target="https://example.invalid" TargetMode="External"/></Relationships>')
        r = convert("a.docx", docx({"word/document.xml": DOC, "word/_rels/document.xml.rels": rels}))
        self.assertTrue(any("quan hệ ngoài" in w for w in r["warnings"]))
    def test_unsupported_ext(self):
        with self.assertRaises(ConvertError): convert("a.pdf", b"%PDF")
    def test_oversize(self):
        with self.assertRaises(ConvertError): convert("a.txt", b"x" * (MAX_INPUT + 1))
    def test_binary_nul(self):
        with self.assertRaises(ConvertError): convert("a.txt", b"a\x00b")
    def test_docx_traversal_warned(self):
        r = convert("a.docx", docx({"word/document.xml": DOC, "../evil.txt": "x"}))
        self.assertTrue(any("nguy hiểm" in w for w in r["warnings"]))

if __name__ == "__main__":
    unittest.main()
