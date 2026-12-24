import importlib.util, os, unittest
P=os.path.join(os.path.dirname(__file__),"..","scripts","deps.py")
spec=importlib.util.spec_from_file_location("deps",P); m=importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
LOCK={"lockfileVersion":3,"packages":{"":{"name":"app"},"node_modules/a":{"version":"1.0.0","license":"MIT"},
      "node_modules/b":{"version":"2.0.0","license":"GPL-3.0-only"},"node_modules/c":{"version":"0.1.0"},
      "node_modules/x/node_modules/a":{"version":"0.9.0","license":"Apache-2.0"}}}
class T(unittest.TestCase):
    def test_mit_permissive(self): self.assertEqual(m.classify("MIT"),"permissive")
    def test_apache(self): self.assertEqual(m.classify("Apache-2.0"),"permissive")
    def test_gpl_strong(self): self.assertEqual(m.classify("GPL-3.0-only"),"copyleft-strong")
    def test_agpl_strong(self): self.assertEqual(m.classify("AGPL-3.0"),"copyleft-strong")
    def test_lgpl_weak(self): self.assertEqual(m.classify("LGPL-3.0"),"copyleft-weak")
    def test_mpl_weak(self): self.assertEqual(m.classify("MPL-2.0"),"copyleft-weak")
    def test_unknown_none(self): self.assertEqual(m.classify(None),"unknown")
    def test_unknown_weird(self): self.assertEqual(m.classify("LicenseRef-Fake"),"unknown")
    def test_or_permissive(self): self.assertEqual(m.classify("(MIT OR GPL-3.0)"),"permissive")
    def test_and_strong(self): self.assertEqual(m.classify("MIT AND GPL-3.0"),"copyleft-strong")
    def test_parse_lock_count(self): self.assertEqual(len(m.parse_package_lock(LOCK)),4)
    def test_parse_lock_v1(self):
        e=m.parse_package_lock({"dependencies":{"a":{"version":"1.0","license":"MIT"}}})
        self.assertEqual(e[0]["name"],"a")
    def test_audit_summary(self):
        s=m.audit_entries(m.parse_package_lock(LOCK))["summary"]
        self.assertEqual(s["permissive"],2); self.assertEqual(s["copyleft-strong"],1); self.assertEqual(s["unknown"],1)
    def test_duplicate_versions(self):
        d=m.audit_entries(m.parse_package_lock(LOCK))["duplicate_versions"]; self.assertIn("a",d)
    def test_vuln_not_checked(self):
        e=m.audit_entries(m.parse_package_lock(LOCK))["entries"]; self.assertTrue(all(x["vuln"]=="not_checked_offline" for x in e))
    def test_req_pinned(self):
        e=m.parse_requirements("abc==1.2.3\n"); self.assertFalse(e[0]["unpinned"])
    def test_req_unpinned(self):
        e=m.parse_requirements("abc>=1.0\n"); self.assertTrue(e[0]["unpinned"])
    def test_req_no_version(self):
        e=m.parse_requirements("abc\n"); self.assertTrue(e[0]["unpinned"])
    def test_req_comment_skip(self): self.assertEqual(m.parse_requirements("# x\n\n"),[])
    def test_req_git_flag(self):
        e=m.parse_requirements("git+https://example.invalid/repo.git\n")
        self.assertEqual(e[0]["source_kind"],"git")
        self.assertIn("nguon-git-ngoai-registry",m.audit_entries(e)["entries"][0]["flags"])
    def test_adversarial_license_case(self): self.assertEqual(m.classify("mit"),"permissive")
    def test_adversarial_empty_lock(self): self.assertEqual(m.audit_entries([])["count"],0)
if __name__=="__main__": unittest.main()
