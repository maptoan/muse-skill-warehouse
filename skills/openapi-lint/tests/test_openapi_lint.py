import copy, importlib.util, pathlib, unittest
p=pathlib.Path(__file__).resolve().parents[1]/"scripts/openapi_lint.py"
s=importlib.util.spec_from_file_location("m",p); m=importlib.util.module_from_spec(s); s.loader.exec_module(m)
GOOD={"openapi":"3.0.3","info":{"title":"Demo","version":"1.0.0"},"servers":[{"url":"https://api.example.com"}],
 "components":{"securitySchemes":{"bearer":{"type":"http","scheme":"bearer"}},"schemas":{"User":{"type":"object"}}},
 "paths":{"/users":{"get":{"operationId":"listUsers","summary":"List","responses":{"200":{"description":"ok"},"401":{"description":"no"}}},
   "post":{"operationId":"createUser","summary":"Create","requestBody":{},"responses":{"201":{"description":"made"},"400":{"description":"bad"}}}},
  "/users/{id}":{"get":{"operationId":"getUser","summary":"Get","parameters":[{"name":"id","in":"path","required":True}],
   "responses":{"200":{"description":"ok","content":{"application/json":{"schema":{"$ref":"#/components/schemas/User"}}}},"404":{"description":"nf"}}}}}}
def codes(d): return {x["code"] for x in m.lint(d)}
YAML="""openapi: 3.0.3
info:
  title: Demo YAML
  version: 1.0.0
servers:
  - url: https://api.example.com
paths:
  /items:
    get:
      operationId: listItems
      summary: List
      responses:
        '200':
          description: ok
        '500':
          description: err
"""
class T(unittest.TestCase):
 def mod(self,fn):
  d=copy.deepcopy(GOOD); fn(d); return d
 def test_good(self): self.assertEqual([x for x in m.lint(GOOD) if x["severity"]=="error"],[])
 def test_yaml_parse(self):
  d=m.parse_yaml(YAML); self.assertEqual(d["info"]["title"],"Demo YAML"); self.assertEqual(d["servers"][0]["url"],"https://api.example.com")
 def test_yaml_lint_ok(self): self.assertEqual([x for x in m.lint(m.parse_yaml(YAML)) if x["severity"]=="error"],[])
 def test_root(self): self.assertIn("ROOT",codes([]))
 def test_version(self): self.assertIn("VERSION",codes(self.mod(lambda d:d.update(openapi="2.0"))))
 def test_swagger2(self): self.assertIn("SWAGGER2",codes({"swagger":"2.0","info":{"title":"x","version":"1"},"paths":{}}))
 def test_title(self): self.assertIn("TITLE",codes(self.mod(lambda d:d["info"].pop("title"))))
 def test_info_ver(self): self.assertIn("INFO_VER",codes(self.mod(lambda d:d["info"].pop("version"))))
 def test_http_warn(self): self.assertIn("HTTP",codes(self.mod(lambda d:d.update(servers=[{"url":"http://api.example.com"}]))))
 def test_internal_server(self): self.assertIn("INTERNAL_SERVER",codes(self.mod(lambda d:d.update(servers=[{"url":"https://10.0.0.5"}]))))
 def test_internal_path(self): self.assertIn("INTERNAL_PATH",codes(self.mod(lambda d:d["paths"].update({"/internal/debug":d["paths"]["/users"]}))))
 def test_no_paths(self): self.assertIn("PATHS",codes(self.mod(lambda d:d.update(paths={}))))
 def test_opid_dup(self): self.assertIn("OPID_DUP",codes(self.mod(lambda d:d["paths"]["/users"]["post"].update(operationId="listUsers"))))
 def test_opid_missing(self): self.assertIn("OPID",codes(self.mod(lambda d:d["paths"]["/users"]["get"].pop("operationId"))))
 def test_path_param(self): self.assertIn("PATH_PARAM",codes(self.mod(lambda d:d["paths"]["/users/{id}"]["get"].pop("parameters"))))
 def test_param_req(self): self.assertIn("PARAM_REQ",codes(self.mod(lambda d:d["paths"]["/users/{id}"]["get"]["parameters"][0].update(required=False))))
 def test_no_2xx(self): self.assertIn("RESP_2XX",codes(self.mod(lambda d:d["paths"]["/users"]["get"].update(responses={"404":{"description":"x"}}))))
 def test_no_responses(self): self.assertIn("RESPONSES",codes(self.mod(lambda d:d["paths"]["/users"]["get"].pop("responses"))))
 def test_resp_desc(self): self.assertIn("RESP_DESC",codes(self.mod(lambda d:d["paths"]["/users"]["get"]["responses"].update({"200":{}}))))
 def test_ref_broken(self): self.assertIn("REF_BROKEN",codes(self.mod(lambda d:d["components"].update(schemas={}))))
 def test_sec_undef(self): self.assertIn("SEC_UNDEF",codes(self.mod(lambda d:d["paths"]["/users"]["get"].update(security=[{"nope":[]}]))))
 def test_secret_like(self): self.assertIn("SECRET_LIKE",codes(self.mod(lambda d:d["info"].update(description="api_key=FAKE-1234567890"))))
 # đối kháng
 def test_adv_yaml_tab(self):
  with self.assertRaises(ValueError): m.parse_yaml("a:\n\tb: 1")
 def test_adv_yaml_injection_inert(self):
  d=m.parse_yaml("openapi: 3.0.3\ninfo:\n  title: '$(rm -rf /)'\n  version: '1'\npaths: {}\n"); self.assertIn("PATHS",codes(d))
 def test_adv_deep_nesting_no_crash(self):
  d=copy.deepcopy(GOOD); cur=d
  for i in range(50): cur["x"]={}; cur=cur["x"]
  self.assertIsInstance(m.lint(d),list)
if __name__=="__main__": unittest.main()
