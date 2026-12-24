import importlib.util, pathlib, unittest
p=pathlib.Path(__file__).resolve().parents[1]/"scripts/a11y_audit.py"
spec=importlib.util.spec_from_file_location("m",p); m=importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
def codes(h): return {x["code"] for x in m.audit(h)}
GOOD='<!doctype html><html lang="vi"><head><title>Trang</title></head><body><main><h1>Tiêu đề</h1><img src="a.png" alt="Biểu đồ doanh thu"><label for="e">Email</label><input id="e" type="email"><button>Lưu</button><p style="color:#000000;background-color:#ffffff">Chữ</p></main></body></html>'
class T(unittest.TestCase):
 def test_good(self): self.assertEqual([x for x in m.audit(GOOD) if x["severity"]=="error"],[])
 def test_lang(self): self.assertIn("LANG",codes(GOOD.replace(' lang="vi"',"")))
 def test_title(self): self.assertIn("TITLE",codes(GOOD.replace("<title>Trang</title>","")))
 def test_alt_missing(self): self.assertIn("IMG_ALT",codes(GOOD.replace(' alt="Biểu đồ doanh thu"',"")))
 def test_alt_empty_decorative_ok(self): self.assertNotIn("IMG_ALT",codes(GOOD.replace('alt="Biểu đồ doanh thu"','alt=""')))
 def test_alt_vague(self): self.assertIn("ALT_VAGUE",codes(GOOD.replace('alt="Biểu đồ doanh thu"','alt="image"')))
 def test_label_missing(self): self.assertIn("LABEL",codes(GOOD.replace('<label for="e">Email</label>',"")))
 def test_aria_label_ok(self): self.assertNotIn("LABEL",codes(GOOD.replace('<label for="e">Email</label>',"").replace('<input id="e"','<input aria-label="Email" id="e"')))
 def test_placeholder(self): self.assertIn("PLACEHOLDER_LABEL",codes(GOOD.replace('<label for="e">Email</label>',"").replace('type="email"','type="email" placeholder="Email"')))
 def test_contrast_low(self): self.assertIn("CONTRAST",codes(GOOD.replace("#000000","#aaaaaa")))
 def test_contrast_ratio_bw(self): self.assertAlmostEqual(m.contrast((0,0,0),(255,255,255)),21.0,places=1)
 def test_contrast_large_text(self):
  h=GOOD.replace('style="color:#000000;background-color:#ffffff"','style="color:#8a8a8a;background-color:#ffffff;font-size:24px"')
  self.assertNotIn("CONTRAST",codes(h))
 def test_tabindex_positive(self): self.assertIn("TABINDEX",codes(GOOD.replace("<button>",'<button tabindex="3">')))
 def test_tabindex_zero_ok(self): self.assertNotIn("TABINDEX",codes(GOOD.replace("<button>",'<button tabindex="0">')))
 def test_outline_none(self): self.assertIn("FOCUS_OUTLINE",codes(GOOD.replace("<button>",'<button style="outline:none">')))
 def test_click_div(self): self.assertIn("CLICK_DIV",codes(GOOD.replace("<button>Lưu</button>",'<div onclick="x()">Lưu</div>')))
 def test_role_button_no_focus(self): self.assertIn("ROLE_FOCUS",codes(GOOD.replace("<button>Lưu</button>",'<div role="button">Lưu</div>')))
 def test_heading_skip(self): self.assertIn("HEADING_SKIP",codes(GOOD.replace("<h1>Tiêu đề</h1>","<h1>A</h1><h3>B</h3>")))
 def test_dup_id(self): self.assertIn("DUP_ID",codes(GOOD.replace("<button>",'<button id="e">')))
 def test_aria_ref_broken(self): self.assertIn("ARIA_REF",codes(GOOD.replace("<button>",'<button aria-labelledby="khong-co">')))
 def test_aria_hidden_focus(self): self.assertIn("ARIA_HIDDEN_FOCUS",codes(GOOD.replace("<button>",'<button aria-hidden="true">')))
 def test_landmark(self): self.assertIn("LANDMARK",codes(GOOD.replace("<main>","<div>").replace("</main>","</div>")))
 def test_color_parse(self):
  self.assertEqual(m.parse_color("#fff"),(255,255,255)); self.assertEqual(m.parse_color("rgb(1,2,3)"),(1,2,3)); self.assertIsNone(m.parse_color("var(--x)"))
 # đối kháng
 def test_adv_script_not_executed(self):
  h=GOOD.replace("</body>",'<script>window.x=1;document.write("<img>")</script></body>')
  self.assertNotIn("IMG_ALT",codes(h))
 def test_adv_malformed(self): self.assertIsInstance(m.audit("<html><body><img"),list)
 def test_adv_empty(self): self.assertIn("NO_HTML",codes(""))
 def test_adv_entity_alt(self): self.assertNotIn("IMG_ALT",codes(GOOD.replace('alt="Biểu đồ doanh thu"','alt="A &amp; B"')))
if __name__=="__main__": unittest.main()
