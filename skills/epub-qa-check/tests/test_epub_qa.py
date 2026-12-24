import importlib.util, pathlib, tempfile, unittest, zipfile
P = pathlib.Path(__file__).resolve().parents[1] / "scripts" / "epub_qa.py"
spec = importlib.util.spec_from_file_location("epub_qa", P)
m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)

CONTAINER = ('<?xml version="1.0"?><container version="1.0" '
  'xmlns="urn:oasis:names:tc:opendocument:xmlns:container"><rootfiles>'
  '<rootfile full-path="OEBPS/content.opf" media-type="application/oebps-package+xml"/>'
  '</rootfiles></container>')
OPF = ('<?xml version="1.0"?><package xmlns="http://www.idpf.org/2007/opf" version="3.0" '
  'unique-identifier="uid"><metadata xmlns:dc="http://purl.org/dc/elements/1.1/">'
  '<dc:identifier id="uid">urn:uuid:fake-0000</dc:identifier><dc:title>Sách giả</dc:title>'
  '<dc:language>vi</dc:language></metadata><manifest>'
  '<item id="nav" href="nav.xhtml" media-type="application/xhtml+xml" properties="nav"/>'
  '<item id="c1" href="c1.xhtml" media-type="application/xhtml+xml"/>'
  '<item id="img" href="img.png" media-type="image/png"/></manifest>'
  '<spine><itemref idref="c1"/></spine></package>')
NAV = ('<?xml version="1.0"?><html xmlns="http://www.w3.org/1999/xhtml"><head><title>Mục lục</title></head>'
       '<body><nav><ol><li><a href="c1.xhtml">Chương 1</a></li></ol></nav></body></html>')
C1 = ('<?xml version="1.0"?><html xmlns="http://www.w3.org/1999/xhtml"><head><title>C1</title></head>'
      '<body><p>Xin chào</p><img src="img.png" alt="giả"/></body></html>')

def build(tmp, overrides=None, drop=(), mimetype_first=True, mimetype_stored=True):
    files = {"mimetype": b"application/epub+zip",
             "META-INF/container.xml": CONTAINER,
             "OEBPS/content.opf": OPF, "OEBPS/nav.xhtml": NAV,
             "OEBPS/c1.xhtml": C1, "OEBPS/img.png": b"\x89PNG fake"}
    if overrides: files.update(overrides)
    for d in drop: files.pop(d, None)
    path = pathlib.Path(tmp) / "book.epub"
    names = list(files)
    if not mimetype_first and "mimetype" in names:
        names.remove("mimetype"); names.insert(1, "mimetype")
    with zipfile.ZipFile(path, "w") as z:
        for n in names:
            ct = zipfile.ZIP_STORED if (n == "mimetype" and mimetype_stored) else zipfile.ZIP_DEFLATED
            z.writestr(zipfile.ZipInfo(n), files[n], compress_type=ct)
    return str(path)

class TestEpub(unittest.TestCase):
    def setUp(self): self.tmp = tempfile.mkdtemp()
    def codes(self, **kw): return [i["code"] for i in m.check_epub(build(self.tmp, **kw))["issues"]]
    def test_good_epub_ok(self):
        r = m.check_epub(build(self.tmp))
        self.assertTrue(r["ok"], r["issues"]); self.assertEqual(r["spine_items"], 1)
    def test_not_zip(self):
        p = pathlib.Path(self.tmp) / "x.epub"; p.write_bytes(b"nope")
        self.assertEqual(m.check_epub(str(p))["issues"][0]["code"], "not-zip")
    def test_mimetype_not_first(self): self.assertIn("mimetype-not-first", self.codes(mimetype_first=False))
    def test_mimetype_compressed(self): self.assertIn("mimetype-compressed", self.codes(mimetype_stored=False))
    def test_mimetype_content(self):
        self.assertIn("mimetype-content", self.codes(overrides={"mimetype": b"text/plain"}))
    def test_container_missing(self): self.assertIn("container-missing", self.codes(drop=["META-INF/container.xml"]))
    def test_container_broken(self):
        self.assertIn("container-xml-broken", self.codes(overrides={"META-INF/container.xml": "<container"}))
    def test_opf_missing(self): self.assertIn("opf-missing", self.codes(drop=["OEBPS/content.opf"]))
    def test_opf_broken(self):
        self.assertIn("opf-xml-broken", self.codes(overrides={"OEBPS/content.opf": "<package"}))
    def test_metadata_title_missing(self):
        self.assertIn("metadata-missing-title", self.codes(
            overrides={"OEBPS/content.opf": OPF.replace("<dc:title>Sách giả</dc:title>", "")}))
    def test_metadata_language_missing(self):
        self.assertIn("metadata-missing-language", self.codes(
            overrides={"OEBPS/content.opf": OPF.replace("<dc:language>vi</dc:language>", "")}))
    def test_manifest_file_missing(self): self.assertIn("manifest-file-missing", self.codes(drop=["OEBPS/img.png"]))
    def test_manifest_duplicate_id(self):
        opf = OPF.replace('<item id="img"', '<item id="c1" href="img.png" media-type="image/png"/><item id="img"')
        self.assertIn("manifest-duplicate-id", self.codes(overrides={"OEBPS/content.opf": opf}))
    def test_spine_unknown(self):
        self.assertIn("spine-unknown-idref", self.codes(
            overrides={"OEBPS/content.opf": OPF.replace('idref="c1"', 'idref="nope"')}))
    def test_spine_empty(self):
        self.assertIn("spine-empty", self.codes(
            overrides={"OEBPS/content.opf": OPF.replace("<itemref idref=\"c1\"/>", "")}))
    def test_toc_missing(self):
        self.assertIn("toc-missing", self.codes(
            overrides={"OEBPS/content.opf": OPF.replace(' properties="nav"', "")}))
    def test_link_broken(self):
        self.assertIn("link-broken", self.codes(
            overrides={"OEBPS/nav.xhtml": NAV.replace("c1.xhtml", "missing.xhtml")}))
    def test_image_missing(self):
        self.assertIn("image-missing", self.codes(
            overrides={"OEBPS/c1.xhtml": C1.replace("img.png", "gone.jpg")}))
    def test_xhtml_broken(self):
        self.assertIn("xhtml-xml-broken", self.codes(
            overrides={"OEBPS/c1.xhtml": "<html><body><p>chưa đóng"}))
    def test_image_not_in_manifest(self):
        self.assertIn("image-not-in-manifest", self.codes(overrides={"OEBPS/extra.jpg": b"fake"}))
    def test_external_link_ignored(self):
        c1 = C1.replace("</body>", '<a href="https://example.com/x">ngoài</a></body>')
        self.assertNotIn("link-broken", self.codes(overrides={"OEBPS/c1.xhtml": c1}))
    def test_anchor_ignored(self):
        c1 = C1.replace("</body>", '<a href="#top">lên</a></body>')
        self.assertNotIn("link-broken", self.codes(overrides={"OEBPS/c1.xhtml": c1}))
    def test_manifest_no_media_type(self):
        self.assertIn("manifest-no-media-type", self.codes(
            overrides={"OEBPS/content.opf": OPF.replace(' media-type="image/png"', "")}))

class TestMutation(unittest.TestCase):
    def setUp(self): self.tmp = tempfile.mkdtemp()
    def _mutant(self, old, new):
        src = P.read_text(); self.assertIn(old, src)
        ns = {}; exec(compile(src.replace(old, new, 1), "mutant", "exec"), ns); return ns
    def test_mut_mimetype_first_killed(self):
        ns = self._mutant('names[0] != "mimetype"', "False")
        codes = [i["code"] for i in ns["check_epub"](build(self.tmp, mimetype_first=False))["issues"]]
        self.assertNotIn("mimetype-not-first", codes)
    def test_mut_link_check_killed(self):
        ns = self._mutant("if target and target not in nameset:", "if False:")
        codes = [i["code"] for i in ns["check_epub"](build(
            self.tmp, overrides={"OEBPS/nav.xhtml": NAV.replace("c1.xhtml", "missing.xhtml")}))["issues"]]
        self.assertNotIn("link-broken", codes)
    def test_mut_toc_killed(self):
        ns = self._mutant("if not has_nav and not has_ncx:", "if False:")
        codes = [i["code"] for i in ns["check_epub"](build(
            self.tmp, overrides={"OEBPS/content.opf": OPF.replace(' properties="nav"', "")}))["issues"]]
        self.assertNotIn("toc-missing", codes)

if __name__ == "__main__":
    unittest.main()
