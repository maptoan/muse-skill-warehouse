import importlib.util, json, pathlib, unittest
P = pathlib.Path(__file__).resolve().parents[1] / "scripts" / "secret_scan.py"
spec = importlib.util.spec_from_file_location("secret_scan", P)
m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)

FAKE_AWS = "AKIA" + "FAKE1234567890AB"
FAKE_GOOGLE = "AIza" + "FAKE" + "x" * 31
FAKE_GH = "ghp_" + "FAKE" + "y" * 32
FAKE_SLACK = "xoxb-" + "FAKE12345678"
FAKE_STRIPE = "sk_live_" + "FAKE" + "z" * 16
FAKE_JWT = "eyJ" + "FAKE12345" + ".eyJ" + "FAKE67890" + "." + "FAKEsig123"
FAKE_PW = "FAKE-pass-98765"
FAKE_PRIV = "-----BEGIN " + "PRIV" + "ATE KEY-----"
ALL_FAKES = [FAKE_AWS, FAKE_GOOGLE, FAKE_GH, FAKE_SLACK, FAKE_STRIPE, FAKE_JWT, FAKE_PW]

class TestScan(unittest.TestCase):
    def kinds(self, text): return [f["kind"] for f in m.scan_text(text)]
    def test_aws(self): self.assertIn("aws-access-key", self.kinds("k=" + FAKE_AWS))
    def test_google(self): self.assertIn("google-api-key", self.kinds(FAKE_GOOGLE))
    def test_github(self): self.assertIn("github-token", self.kinds(FAKE_GH))
    def test_slack(self): self.assertIn("slack-token", self.kinds(FAKE_SLACK))
    def test_stripe(self): self.assertIn("stripe-key", self.kinds(FAKE_STRIPE))
    def test_jwt(self): self.assertIn("jwt", self.kinds(FAKE_JWT))
    def test_private_key_header(self): self.assertIn("private-key-header", self.kinds(FAKE_PRIV))
    def test_password_assignment(self): self.assertIn("generic-assignment", self.kinds(f'password = "{FAKE_PW}"'))
    def test_api_key_assignment(self): self.assertTrue(m.scan_text("api_key: FAKEkey123456"))
    def test_bearer(self): self.assertIn("bearer-token", self.kinds("Authorization: Bearer FAKEtoken123456789"))
    def test_url_credential(self): self.assertIn("url-credential", self.kinds("postgres://user:FAKEpass99@host/db"))
    def test_gitlab(self): self.assertIn("gitlab-token", self.kinds("glpat-" + "FAKE" + "q" * 16))
    def test_all_fakes_caught_100pct(self):
        text = "\n".join(ALL_FAKES + [FAKE_PRIV, f'password="{FAKE_PW}"'])
        self.assertGreaterEqual(len(m.scan_text(text)), 8)
    def test_output_never_contains_value(self):
        text = "\n".join(ALL_FAKES + [f'password="{FAKE_PW}"'])
        out = json.dumps(m.scan_text(text))
        for v in ALL_FAKES:
            self.assertNotIn(v, out)
    def test_tail_redacted_shape(self):
        f = m.scan_text(FAKE_AWS)[0]
        self.assertTrue(f["tail_redacted"].startswith("****"))
        self.assertLessEqual(len(f["tail_redacted"]), 6)
    def test_line_column(self):
        f = m.scan_text("ok\nxx " + FAKE_AWS)[0]
        self.assertEqual((f["line"], f["column"]), (2, 4))
    def test_placeholder_ignored(self): self.assertEqual(m.scan_text('api_key = "FAKE-changeme"'), [])
    def test_env_ref_ignored(self): self.assertEqual(m.scan_text("api_key = os.environ['K']"), [])
    def test_template_ignored(self): self.assertEqual(m.scan_text("token = ${TOKEN}"), [])
    def test_clean_code(self): self.assertEqual(m.scan_text("def add(a,b):\n    return a+b\n"), [])
    def test_word_password_prose(self):
        self.assertTrue(m.scan_text("password = requiredFAKE"))  # khoá password: bắt cả giá trị yếu
    def test_diff_only_added(self):
        diff = ("--- a/x.py\n+++ b/x.py\n@@ -1,2 +1,2 @@\n"
                f"-k = '{FAKE_AWS}'\n+k = '{FAKE_GOOGLE}'\n context\n")
        f = m.scan_diff(diff)
        self.assertEqual(len(f), 1); self.assertEqual(f[0]["path"], "x.py"); self.assertEqual(f[0]["line"], 1)
    def test_diff_clean(self):
        self.assertEqual(m.scan_diff("+++ b/x\n@@ -1 +1 @@\n+print(1)\n"), [])
    def test_multiline_positions(self):
        f = m.scan_text("\n\n" + FAKE_GH)
        self.assertEqual(f[0]["line"], 3)

class TestMutation(unittest.TestCase):
    def _mutant(self, old, new):
        src = P.read_text(); self.assertIn(old, src)
        ns = {}; exec(compile(src.replace(old, new, 1), "mutant", "exec"), ns); return ns
    def test_mut_aws_pattern_killed(self):
        ns = self._mutant("(?:AKIA|ASIA)", "(?:AKIX|ASIA)")
        self.assertEqual(ns["scan_text"](FAKE_AWS), [])
        self.assertTrue(m.scan_text(FAKE_AWS))
    def test_mut_tail_leaks_killed(self):
        ns = self._mutant('return "****" + v[-2:]', 'return v')
        self.assertIn(FAKE_AWS, json.dumps(ns["scan_text"](FAKE_AWS)))
        self.assertNotIn(FAKE_AWS, json.dumps(m.scan_text(FAKE_AWS)))
    def test_mut_placeholder_gate_killed(self):
        ns = self._mutant("if _is_placeholder(value):\n                        continue",
                          "if False:\n                        continue")
        self.assertTrue(ns["scan_text"]('api_key = "FAKE-your-key-here1"'))
        self.assertEqual(m.scan_text('api_key = "FAKE-your-key-here1"'), [])

if __name__ == "__main__":
    unittest.main()
