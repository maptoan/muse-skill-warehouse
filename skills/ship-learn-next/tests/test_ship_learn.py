import importlib.util, pathlib, unittest
P = pathlib.Path(__file__).resolve().parents[1] / "scripts" / "ship_learn_next.py"
spec = importlib.util.spec_from_file_location("sl", P); sl = importlib.util.module_from_spec(spec); spec.loader.exec_module(sl)
GOOD = {"goal": "Viết trang web một trang", "product": "trang web chạy được", "minutes_per_day": 30, "days": 14}

class T(unittest.TestCase):
    def setUp(self): self.r = sl.build(GOOD)
    def test_plan_length(self): self.assertEqual(len(self.r["plan"]), 14)
    def test_total_minutes(self): self.assertEqual(self.r["total_minutes"], 420)
    def test_every_task_measurable(self):
        for t in self.r["plan"]:
            self.assertTrue(t["metric"] and t["target"] and t["evidence"])
    def test_days_sequential(self): self.assertEqual([t["day"] for t in self.r["plan"]], list(range(1, 15)))
    def test_four_phases(self): self.assertEqual(len({t["phase"] for t in self.r["plan"]}), 4)
    def test_checkpoints(self): self.assertEqual(len(self.r["checkpoints"]), 4)
    def test_product_in_tasks(self): self.assertTrue(all("trang web chạy được" in t["task"] for t in self.r["plan"]))
    def test_missing_goal(self): self.assertIn("errors", sl.build({**GOOD, "goal": ""}))
    def test_missing_product(self): self.assertIn("errors", sl.build({**GOOD, "product": ""}))
    def test_minutes_too_small(self): self.assertIn("errors", sl.build({**GOOD, "minutes_per_day": 1}))
    def test_minutes_bool_rejected(self): self.assertIn("errors", sl.build({**GOOD, "minutes_per_day": True}))
    def test_days_too_few(self): self.assertIn("errors", sl.build({**GOOD, "days": 2}))
    def test_days_bool_rejected(self): self.assertIn("errors", sl.build({**GOOD, "days": True}))
    def test_minutes_string_rejected(self): self.assertIn("errors", sl.build({**GOOD, "minutes_per_day": "30"}))
    def test_vague_goal_warns(self):
        r = sl.build({**GOOD, "goal": "giỏi hơn", "product": ""})
        self.assertTrue(r["warnings"])
    def test_min_days_ok(self): self.assertEqual(len(sl.build({**GOOD, "days": 4})["plan"]), 4)
    def test_odd_days(self): self.assertEqual(len(sl.build({**GOOD, "days": 15})["plan"]), 15)
    def test_feedback_loop(self): self.assertIn("đo metric", self.r["feedback_loop"])
    def test_checkpoint_repeat_rule(self): self.assertTrue(all("lặp lại" in c["check"] for c in self.r["checkpoints"]))
    def test_no_network_code(self):
        src = P.read_text(encoding="utf-8")
        for bad in ("urllib", "requests", "socket", "subprocess"): self.assertNotIn(bad, src)
    def test_empty_spec(self): self.assertGreaterEqual(len(sl.build({})["errors"]), 3)
    def test_deterministic(self): self.assertEqual(sl.build(GOOD), self.r)

if __name__ == "__main__": unittest.main()
