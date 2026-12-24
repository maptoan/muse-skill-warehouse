import pathlib, sys, tempfile, unittest
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
import prompt_registry as pr

class TestRegistry(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.reg = pr.Registry(self.tmp.name)
    def tearDown(self): self.tmp.cleanup()
    def test_add_v1(self):
        r = self.reg.add("tom-tat", "prompt gia mot")
        self.assertEqual(r["version"], 1); self.assertFalse(r["duplicate"])
    def test_add_v2(self):
        self.reg.add("tom-tat", "ban mot"); r = self.reg.add("tom-tat", "ban hai")
        self.assertEqual(r["version"], 2)
    def test_duplicate_no_new_version(self):
        self.reg.add("tom-tat", "giong nhau"); r = self.reg.add("tom-tat", "giong nhau")
        self.assertTrue(r["duplicate"]); self.assertEqual(r["version"], 1)
        self.assertEqual(self.reg.list()[0]["versions"], 1)
    def test_hash_stable(self):
        self.assertEqual(pr.sha("abc"), pr.sha("abc"))
        self.assertEqual(len(pr.sha("abc")), 64)
    def test_show_latest(self):
        self.reg.add("a-prompt", "mot"); self.reg.add("a-prompt", "hai")
        self.assertEqual(self.reg.show("a-prompt"), "hai")
    def test_show_version(self):
        self.reg.add("a-prompt", "mot"); self.reg.add("a-prompt", "hai")
        self.assertEqual(self.reg.show("a-prompt", 1), "mot")
    def test_show_missing(self):
        with self.assertRaises(ValueError): self.reg.show("chua-co")
    def test_diff(self):
        self.reg.add("a-prompt", "dong mot\n"); self.reg.add("a-prompt", "dong hai\n")
        d = self.reg.diff("a-prompt", 1, 2)
        self.assertIn("-dong mot", d); self.assertIn("+dong hai", d)
    def test_diff_same_empty(self):
        self.reg.add("a-prompt", "mot")
        self.assertEqual(self.reg.diff("a-prompt", 1, 1), "")
    def test_list_sorted(self):
        self.reg.add("zeta", "x"); self.reg.add("alpha", "y")
        self.assertEqual([i["name"] for i in self.reg.list()], ["alpha", "zeta"])
    def test_verify_ok(self):
        self.reg.add("a-prompt", "mot"); self.assertEqual(self.reg.verify(), [])
    def test_verify_detects_tamper(self):
        self.reg.add("a-prompt", "mot")
        p = pathlib.Path(self.tmp.name) / "a-prompt" / "v001.txt"
        p.write_text("bi sua", encoding="utf-8")
        self.assertTrue(self.reg.verify())
    def test_empty_prompt_rejected(self):
        with self.assertRaises(ValueError): self.reg.add("a-prompt", "   ")
    def test_name_traversal_rejected(self):
        for bad in ("../evil", "a/b", "A Hoa", "-dau", "", "a" * 65, "a.b"):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError): self.reg.add(bad, "noi dung")
    def test_name_ok(self):
        self.assertEqual(pr.check_name("tom-tat_v2"), "tom-tat_v2")
    def test_secret_api_key_rejected(self):
        with self.assertRaises(ValueError):
            self.reg.add("a-prompt", "key la sk-" + "A" * 24)
    def test_secret_private_key_rejected(self):
        with self.assertRaises(ValueError):
            self.reg.add("a-prompt", "-----BEGIN "+"PRIVATE KEY----- gia")
    def test_secret_password_rejected(self):
        with self.assertRaises(ValueError):
            self.reg.add("a-prompt", "password: gia123456")
    def test_secret_not_in_error(self):
        fake = "sk-" + "B" * 24
        with self.assertRaises(ValueError) as cm: self.reg.add("a-prompt", fake)
        self.assertNotIn(fake, str(cm.exception))
    def test_no_delete_command(self):
        src = pathlib.Path(pr.__file__).read_text(encoding="utf-8")
        self.assertNotIn('"delete"', src); self.assertNotIn("os.remove", src)
    def test_no_network_in_source(self):
        src = pathlib.Path(pr.__file__).read_text(encoding="utf-8")
        for bad in ("socket", "urllib", "requests", "subprocess"):
            self.assertNotIn(bad, src)
    def test_cli_flow(self):
        root = self.tmp.name
        self.assertEqual(pr.main(["--root", root, "add", "tom-tat", "--text", "ban mot"]), 0)
        self.assertEqual(pr.main(["--root", root, "add", "tom-tat", "--text", "ban hai"]), 0)
        self.assertEqual(pr.main(["--root", root, "verify"]), 0)
        self.assertEqual(pr.main(["--root", root, "list"]), 0)

if __name__ == "__main__":
    unittest.main()
