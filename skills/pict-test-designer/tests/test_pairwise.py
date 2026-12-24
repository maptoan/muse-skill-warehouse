import importlib.util, itertools, pathlib, unittest
p=pathlib.Path(__file__).resolve().parents[1]/"scripts/pairwise.py"
spec=importlib.util.spec_from_file_location("m",p); m=importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
def brute_missing(params,cases,constraints=None):
 """Kiểm phủ cặp bằng brute-force độc lập với code sinh."""
 keys=list(params); feasible=set()
 for combo in itertools.product(*[params[k] for k in keys]):
  case=dict(zip(keys,combo))
  if constraints and any(all(case[k]==v for k,v in c.items()) for c in constraints): continue
  for a,b in itertools.combinations(keys,2): feasible.add((a,case[a],b,case[b]))
 got=set()
 for case in cases:
  for a,b in itertools.combinations(keys,2): got.add((a,case[a],b,case[b]))
 return feasible-got
class T(unittest.TestCase):
 def test_2_params_full(self):
  params={"a":[1,2],"b":["x","y"]}; cases=m.generate(params)
  self.assertEqual(brute_missing(params,cases),set()); self.assertEqual(len(cases),4)
 def test_3x3x3(self):
  params={k:[0,1,2] for k in "abc"}; cases=m.generate(params)
  self.assertEqual(brute_missing(params,cases),set()); self.assertLess(len(cases),27)
 def test_4_params(self):
  params={"os":["win","mac","linux"],"browser":["chrome","firefox"],"lang":["vi","en"],"theme":["light","dark"]}
  cases=m.generate(params); self.assertEqual(brute_missing(params,cases),set())
 def test_constraint(self):
  params={"a":[1,2],"b":["x","y"],"c":[True,False]}; cons=[{"a":1,"b":"x"}]
  cases=m.generate(params,cons)
  self.assertEqual(brute_missing(params,cases,cons),set())
  self.assertFalse(any(c["a"]==1 and c["b"]=="x" for c in cases))
 def test_constraint_3way(self):
  params={k:[0,1] for k in "abcd"}; cons=[{"a":0,"b":0,"c":0}]
  cases=m.generate(params,cons); self.assertEqual(brute_missing(params,cases,cons),set())
 def test_seed_case_kept(self):
  params={"a":[1,2],"b":["x","y"],"c":[0,1]}
  cases=m.generate(params,seed_cases=[{"a":1,"b":"x","c":0}])
  self.assertIn({"a":1,"b":"x","c":0},cases); self.assertEqual(brute_missing(params,cases),set())
 def test_seed_forbidden(self):
  with self.assertRaises(ValueError): m.generate({"a":[1,2],"b":["x","y"]},[{"a":1,"b":"x"}],[{"a":1,"b":"x"}])
 def test_deterministic(self):
  params={k:[0,1,2] for k in "abcd"}; self.assertEqual(m.generate(params),m.generate(params))
 def test_coverage_report(self):
  params={"a":[1,2],"b":["x","y"]}; cov=m.coverage(params,m.generate(params))
  self.assertEqual(cov["coverage_pct"],100.0); self.assertEqual(cov["missing"],[])
 def test_single_value_param(self):
  params={"a":[1],"b":["x","y"],"c":[0,1]}; cases=m.generate(params)
  self.assertEqual(brute_missing(params,cases),set())
 def test_many_params(self):
  params={f"p{i}":[0,1,2] for i in range(6)}; cases=m.generate(params)
  self.assertEqual(brute_missing(params,cases),set()); self.assertLess(len(cases),40)
 def test_mixed_types(self):
  params={"n":[1,2.5],"s":["a",None],"b":[True,False]}; cases=m.generate(params)
  self.assertEqual(brute_missing(params,cases),set())
 def test_validate_one_param(self):
  with self.assertRaises(ValueError): m.generate({"a":[1]})
 def test_validate_empty_values(self):
  with self.assertRaises(ValueError): m.generate({"a":[],"b":[1]})
 def test_validate_dup_values(self):
  with self.assertRaises(ValueError): m.generate({"a":[1,1],"b":[2]})
 def test_validate_constraint_unknown_param(self):
  with self.assertRaises(ValueError): m.generate({"a":[1],"b":[2]},[{"z":1,"a":1}])
 def test_validate_constraint_unknown_value(self):
  with self.assertRaises(ValueError): m.generate({"a":[1],"b":[2]},[{"a":9,"b":2}])
 def test_validate_constraint_single(self):
  with self.assertRaises(ValueError): m.generate({"a":[1],"b":[2]},[{"a":1}])
 def test_all_cases_complete(self):
  params={k:[0,1,2] for k in "abcde"}
  for c in m.generate(params): self.assertEqual(set(c),set(params))
 def test_no_duplicate_cases(self):
  params={k:[0,1,2] for k in "abcd"}; cases=m.generate(params)
  self.assertEqual(len({tuple(sorted(c.items())) for c in cases}),len(cases))
 # đối kháng
 def test_adv_constraint_kills_pair(self):
  # cặp a=1,b=x bị cấm hẳn: không được đòi phủ, không được sinh
  params={"a":[1,2],"b":["x","y"],"c":[0,1]}; cons=[{"a":1,"b":"x"}]
  cov=m.coverage(params,m.generate(params,cons),cons); self.assertEqual(cov["coverage_pct"],100.0)
 def test_adv_large_heuristic(self):
  params={f"p{i}":list(range(5)) for i in range(8)}  # 5^8=390625 > ngưỡng brute sinh
  cases=m.generate(params); self.assertEqual(brute_missing(params,cases),set())
 def test_adv_string_values_with_spaces(self):
  params={"a":["x y","z; rm -rf"],"b":["$(evil)","ok"],"c":[0,1]}
  cases=m.generate(params); self.assertEqual(brute_missing(params,cases),set())
if __name__=="__main__": unittest.main()
