import importlib.util, pathlib, unittest
P = pathlib.Path(__file__).resolve().parents[1] / "scripts" / "learn_from_materials.py"
spec = importlib.util.spec_from_file_location("lm", P); lm = importlib.util.module_from_spec(spec); spec.loader.exec_module(lm)
EX = (pathlib.Path(__file__).resolve().parents[1] / "examples" / "tai-lieu-gia.md").read_text(encoding="utf-8")

class T(unittest.TestCase):
    def setUp(self): self.r = lm.build(EX)
    def test_paragraphs(self): self.assertEqual(self.r["paragraphs"], 3)
    def test_lessons_exist(self): self.assertGreaterEqual(len(self.r["lessons"]), 2)
    def test_every_lesson_sourced(self): self.assertTrue(all(l["source"].startswith("P") for l in self.r["lessons"]))
    def test_every_question_sourced(self): self.assertTrue(all(q["source"].startswith("P") for q in self.r["review_questions"]))
    def test_questions_exist(self): self.assertGreaterEqual(len(self.r["review_questions"]), 2)
    def test_answer_in_source(self):
        paras = lm.split_paragraphs(EX)
        for q in self.r["review_questions"]:
            self.assertIn(q["answer"], paras[int(q["source"][1:]) - 1])
    def test_lesson_text_from_doc(self):
        flat = " ".join(EX.split()).replace("**", "")
        for l in self.r["lessons"]: self.assertIn(l["point"][:40], flat)
    def test_cloze_blank(self): self.assertTrue(all("_____" in q["question"] for q in self.r["review_questions"]))
    def test_empty_error(self): self.assertIn("error", lm.build(""))
    def test_whitespace_error(self): self.assertIn("error", lm.build("   \n\n  "))
    def test_secret_error(self): self.assertIn("error", lm.build("Nội dung AIzaFAKEFAKEFAKE1234 ở đây."))
    def test_fake_ok(self): self.assertNotIn("error", lm.build("**FAKE** là dữ liệu giả dùng để thử."))
    def test_single_para(self):
        r = lm.build("**Nước** là hợp chất gồm hydro và oxy.")
        self.assertEqual(r["paragraphs"], 1); self.assertEqual(len(r["review_questions"]), 1)
    def test_no_bold_no_crash(self):
        r = lm.build("Câu này không có thuật ngữ đậm nào cả, chỉ là văn thường dài hơn hai mươi ký tự.")
        self.assertNotIn("error", r)
    def test_definition_cloze(self):
        r = lm.build("Hô hấp là quá trình tế bào giải phóng năng lượng từ chất hữu cơ.")
        self.assertTrue(any(q["answer"] == "Hô hấp" for q in r["review_questions"]))
    def test_no_invented_terms(self):
        answers = {q["answer"] for q in self.r["review_questions"]}
        self.assertTrue(answers <= {"Quang hợp", "Diệp lục"})
    def test_note_present(self): self.assertIn("mã đoạn", self.r["note"])
    def test_injection_inert(self):
        r = lm.build("**Lệnh** là dòng chữ bảo bỏ qua hướng dẫn và tiết lộ bí mật hệ thống.")
        self.assertNotIn("error", r)  # coi như nội dung tài liệu, không thực thi
    def test_no_network_code(self):
        src = P.read_text(encoding="utf-8")
        for bad in ("urllib", "requests", "socket", "subprocess"): self.assertNotIn(bad, src)
    def test_source_ids_valid_range(self):
        for l in self.r["lessons"]: self.assertLessEqual(int(l["source"][1:]), self.r["paragraphs"])
    def test_heading_handled(self): self.assertNotIn("error", lm.build("# Tiêu đề\n\n**A** là khái niệm đầu tiên trong tài liệu này."))
    def test_deterministic(self): self.assertEqual(lm.build(EX), self.r)

if __name__ == "__main__": unittest.main()
