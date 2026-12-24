import importlib.util, pathlib, unittest
p=pathlib.Path(__file__).resolve().parents[1]/"scripts/flaky_scan.py"
s=importlib.util.spec_from_file_location("m",p); m=importlib.util.module_from_spec(s); s.loader.exec_module(m)
def codes(t): return {x["code"] for x in m.scan_text(t)}
CLEAN="beforeEach(()=>reset()); test('a', async()=>{ await page.getByRole('button',{name:'Lưu'}).click(); expect(x).toBe(1); });"
class T(unittest.TestCase):
 def test_clean(self): self.assertEqual(m.scan_text(CLEAN),[])
 def test_sleep(self): self.assertIn("FIXED_SLEEP",codes("test('a',async()=>{await sleep(3000);expect(1).toBe(1)})"))
 def test_wait_timeout(self): self.assertIn("FIXED_SLEEP",codes("await page.waitForTimeout(5000)"))
 def test_only(self): self.assertIn("ONLY",codes("test.only('a',()=>{expect(1).toBe(1)})"))
 def test_skip(self): self.assertIn("SKIP",codes("it.skip('a',()=>{})"))
 def test_retry(self): self.assertIn("RETRY_MASK",codes("retries: 3"))
 def test_retry1_ok(self): self.assertNotIn("RETRY_MASK",codes("retries: 1"))
 def test_real_network(self): self.assertIn("REAL_NETWORK",codes("fetch('https://api.real-example.com/x')"))
 def test_localhost_ok(self): self.assertNotIn("REAL_NETWORK",codes("fetch('http://localhost:3000/x')"))
 def test_random(self): self.assertIn("UNSEEDED_RANDOM",codes("const x=Math.random()"))
 def test_clock(self): self.assertIn("WALL_CLOCK",codes("const t=Date.now()"))
 def test_selector(self): self.assertIn("BRITTLE_SELECTOR",codes("page.locator('div:nth-child(3)')"))
 def test_xpath(self): self.assertIn("BRITTLE_SELECTOR",codes("page.locator('xpath=//button[1]')"))
 def test_storage(self): self.assertIn("SHARED_STATE",codes("localStorage.setItem('k','v')"))
 def test_serial(self): self.assertIn("ORDER_DEP",codes("test.describe.serial('s',()=>{})"))
 def test_no_assert(self): self.assertIn("NO_ASSERT",codes("beforeEach(()=>{}); test('a',()=>{ click(); })"))
 def test_global(self): self.assertIn("GLOBAL_MUTATION",codes("window.__state = {}"))
 def test_networkidle(self): self.assertIn("HARD_WAIT_NETWORK",codes("await page.waitForLoadState('networkidle')"))
 def test_force(self): self.assertIn("FORCE_CLICK",codes("await el.click({force: true})"))
 def test_no_hook(self): self.assertIn("NO_ISOLATION_HOOK",codes("test('a',()=>{expect(1).toBe(1)})"))
 def test_runs_flaky(self):
  stats,iss=m.analyze_runs([{"test":"a","results":["pass","fail","pass"]}])
  self.assertTrue(stats[0]["flaky"]); self.assertIn("FLAKY",{x["code"] for x in iss})
 def test_runs_always_fail(self):
  _,iss=m.analyze_runs([{"test":"a","results":["fail","fail"]}])
  self.assertIn("ALWAYS_FAIL",{x["code"] for x in iss}); self.assertNotIn("FLAKY",{x["code"] for x in iss})
 def test_runs_stable(self):
  stats,iss=m.analyze_runs([{"test":"a","results":["pass"]*5}]); self.assertEqual(iss,[]); self.assertEqual(stats[0]["flake_rate"],0)
 def test_runs_retry_passed(self):
  _,iss=m.analyze_runs([{"test":"a","results":["pass"],"passed_on_retry":True}])
  self.assertIn("RETRY_PASSED",{x["code"] for x in iss})
 # đối kháng
 def test_adv_empty(self): self.assertEqual(m.scan_text(""),[])
 def test_adv_binary_like(self): self.assertIsInstance(m.scan_text("\x00\xff test.only("),list)
 def test_adv_runs_empty(self):
  stats,iss=m.analyze_runs([{"test":"a","results":[]}]); self.assertEqual(stats[0]["runs"],0)
if __name__=="__main__": unittest.main()
