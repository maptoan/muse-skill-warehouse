import copy, importlib.util, pathlib, unittest
p=pathlib.Path(__file__).resolve().parents[1]/"scripts/api_design_check.py"
s=importlib.util.spec_from_file_location("m",p); m=importlib.util.module_from_spec(s); s.loader.exec_module(m)
GOOD={"name":"demo","version":"v1","base_path":"/api/v1","auth":"bearer",
 "error_format":{"code":"string","message":"string","request_id":"string"},
 "pagination":{"style":"cursor","max_page_size":100},
 "rate_limit":{"limit":"100/min","headers":True,"status":429},
 "endpoints":[
  {"method":"GET","path":"/users","status":200,"collection":True,"paginated":True,"errors":[401,429]},
  {"method":"POST","path":"/users","status":201,"creates":True,"idempotent":True,"errors":[400,409]},
  {"method":"GET","path":"/users/{id}","status":200,"errors":[404]},
  {"method":"DELETE","path":"/users/{id}","status":204,"errors":[404]}]}
def codes(d): return {x["code"] for x in m.check(d)}
class T(unittest.TestCase):
 def mod(self,fn):
  d=copy.deepcopy(GOOD); fn(d); return d
 def test_good(self): self.assertEqual([x for x in m.check(GOOD) if x["severity"]=="error"],[])
 def test_root(self): self.assertIn("ROOT",codes([]))
 def test_name(self): self.assertIn("NAME",codes(self.mod(lambda d:d.pop("name"))))
 def test_version(self): self.assertIn("VERSION",codes(self.mod(lambda d:d.update(version="1"))))
 def test_base(self): self.assertIn("BASE",codes(self.mod(lambda d:d.pop("base_path"))))
 def test_error_code(self): self.assertIn("ERROR_FORMAT",codes(self.mod(lambda d:d["error_format"].pop("code"))))
 def test_pagination_style(self): self.assertIn("PAGINATION",codes(self.mod(lambda d:d["pagination"].update(style="random"))))
 def test_page_size_big(self): self.assertIn("PAGE_SIZE",codes(self.mod(lambda d:d["pagination"].update(max_page_size=99999))))
 def test_page_size_zero(self): self.assertIn("PAGE_SIZE",codes(self.mod(lambda d:d["pagination"].update(max_page_size=0))))
 def test_rate_missing(self): self.assertIn("RATE_LIMIT",codes(self.mod(lambda d:d.pop("rate_limit"))))
 def test_rate_status(self): self.assertIn("RATE_STATUS",codes(self.mod(lambda d:d["rate_limit"].update(status=503))))
 def test_auth(self): self.assertIn("AUTH",codes(self.mod(lambda d:d.update(auth="magic"))))
 def test_no_endpoints(self): self.assertIn("ENDPOINTS",codes(self.mod(lambda d:d.update(endpoints=[]))))
 def test_method(self): self.assertIn("METHOD",codes(self.mod(lambda d:d["endpoints"][0].update(method="FETCH"))))
 def test_path_slash(self): self.assertIn("PATH",codes(self.mod(lambda d:d["endpoints"][0].update(path="users"))))
 def test_dup(self): self.assertIn("DUP",codes(self.mod(lambda d:d["endpoints"].append(dict(d["endpoints"][0])))))
 def test_verb_path(self): self.assertIn("VERB_PATH",codes(self.mod(lambda d:d["endpoints"][0].update(path="/get/users"))))
 def test_plural(self): self.assertIn("PLURAL",codes(self.mod(lambda d:d["endpoints"][0].update(path="/user"))))
 def test_singleton_ok(self): self.assertNotIn("PLURAL",codes(self.mod(lambda d:d["endpoints"][0].update(path="/profile",singleton=True))))
 def test_post_201(self): self.assertIn("STATUS_POST",codes(self.mod(lambda d:d["endpoints"][1].update(status=200))))
 def test_delete_status(self): self.assertIn("STATUS_DEL",codes(self.mod(lambda d:d["endpoints"][3].update(status=201))))
 def test_get_status(self): self.assertIn("STATUS_GET",codes(self.mod(lambda d:d["endpoints"][0].update(status=204))))
 def test_err_code_bad(self): self.assertIn("ERR_CODE",codes(self.mod(lambda d:d["endpoints"][0].update(errors=[200]))))
 def test_404(self): self.assertIn("ERR_404",codes(self.mod(lambda d:d["endpoints"][2].update(errors=[401]))))
 def test_collection_page(self): self.assertIn("COLLECTION_PAGE",codes(self.mod(lambda d:d["endpoints"][0].update(paginated=False))))
 # đối kháng
 def test_adv_string_status(self): self.assertIn("STATUS",codes(self.mod(lambda d:d["endpoints"][0].update(status="200"))))
 def test_adv_null_endpoint(self): self.assertIn("EP_TYPE",codes(self.mod(lambda d:d["endpoints"].append(None))))
 def test_adv_injection_text_inert(self):
  d=self.mod(lambda d:d.update(name="x; rm -rf / $(curl evil)")); self.assertEqual([x for x in m.check(d) if x["severity"]=="error"],[])
 def test_adv_page_bool(self): self.assertIn("PAGE_SIZE",codes(self.mod(lambda d:d["pagination"].update(max_page_size=True))))
if __name__=="__main__": unittest.main()
