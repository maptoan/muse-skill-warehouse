import importlib.util, os, tempfile, unittest
P=os.path.join(os.path.dirname(__file__),"..","scripts","anomaly.py")
spec=importlib.util.spec_from_file_location("anomaly",P); m=importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
BASE=[100,101,99,100,102,98,100,101,100,99,101,100]
class T(unittest.TestCase):
    def test_spike(self): self.assertEqual(m.analyze(BASE+[180])["anomalies"][-1]["kind"],"spike")
    def test_dip(self): self.assertEqual(m.analyze(BASE+[20])["anomalies"][-1]["kind"],"dip")
    def test_clean_none(self): self.assertEqual(m.analyze(BASE)["anomalies"],[])
    def test_median(self): self.assertEqual(m.analyze(BASE)["median"],100)
    def test_mad(self): self.assertGreater(m.analyze(BASE)["mad"],0)
    def test_short_error(self): self.assertIn("error",m.analyze([1,2,3]))
    def test_empty_error(self): self.assertIn("error",m.analyze([]))
    def test_constant_no_flag(self): self.assertEqual(m.analyze([5]*10)["anomalies"],[])
    def test_constant_outlier_inf(self):
        a=m.analyze([5]*10+[9])["anomalies"]; self.assertEqual(len(a),1); self.assertEqual(a[0]["robust_z"],"inf")
    def test_drift_up(self): self.assertTrue(m.analyze([10,11,10,11,20,21,20,21])["drift"]["flagged"])
    def test_drift_direction(self): self.assertEqual(m.analyze([20,21,20,21,10,11,10,11])["drift"]["direction"],"down")
    def test_no_drift(self): self.assertFalse(m.analyze(BASE)["drift"]["flagged"])
    def test_threshold_high(self): self.assertEqual(m.analyze(BASE+[130],threshold=99)["anomalies"],[])
    def test_index_correct(self): self.assertEqual(m.analyze(BASE+[180])["anomalies"][-1]["index"],12)
    def test_negative_values(self): self.assertEqual(m.analyze([-10,-11,-9,-10,-10,-11,-9,-10,50])["anomalies"][-1]["kind"],"spike")
    def test_float_values(self): self.assertEqual(m.analyze([1.0,1.1,0.9,1.0,1.0,1.1,0.9,9.9])["anomalies"][-1]["kind"],"spike")
    def test_read_column(self):
        with tempfile.NamedTemporaryFile("w",suffix=".csv",delete=False) as f: f.write("a,b\n1,x\n2,y\n"); p=f.name
        v,s=m.read_column(p,"a"); self.assertEqual(v,[1.0,2.0]); self.assertEqual(s,0)
    def test_read_skips_nonnumeric(self):
        with tempfile.NamedTemporaryFile("w",suffix=".csv",delete=False) as f: f.write("a\n1\nabc\n3\n"); p=f.name
        v,s=m.read_column(p,"a"); self.assertEqual((v,s),([1.0,3.0],1))
    def test_read_missing_column(self):
        with tempfile.NamedTemporaryFile("w",suffix=".csv",delete=False) as f: f.write("a\n1\n"); p=f.name
        with self.assertRaises(ValueError): m.read_column(p,"zzz")
    def test_adversarial_injection_text(self):  # ô chứa công thức/chuỗi độc = bỏ qua, không thực thi
        with tempfile.NamedTemporaryFile("w",suffix=".csv",delete=False) as f: f.write('a\n"=cmd"\n5\n'); p=f.name
        v,s=m.read_column(p,"a"); self.assertEqual((v,s),([5.0],1))
    def test_adversarial_huge_value(self): self.assertEqual(m.analyze(BASE+[10**12])["anomalies"][-1]["kind"],"spike")
    def test_two_spikes(self): self.assertEqual(len(m.analyze(BASE+[180,190])["anomalies"]),2)
if __name__=="__main__": unittest.main()
