import os,sys
src=open(os.path.join(os.path.dirname(__file__),"..","scripts","anomaly.py"),encoding="utf-8").read()
BASE=[100,101,99,100,102,98,100,101,100,99,101,100]
def load(s):
    ns={"__name__":"mut"}; exec(compile(s,"mut","exec"),ns); return ns
orig=load(src)
MUTS=[("ngưỡng z đảo dấu","abs(z)>=threshold","abs(z)<threshold",lambda ns: len(ns["analyze"](BASE+[180])["anomalies"])),
      ("hệ số robust sai","0.6745","0.06745",lambda ns: len(ns["analyze"](BASE+[115])["anomalies"])),
      ("drift tắt cờ","drift_score>=drift_threshold","False",lambda ns: ns["analyze"]([10,11,10,11,20,21,20,21])["drift"]["flagged"])]
killed=0
for name,old,new,probe in MUTS:
    assert old in src,name
    mut=load(src.replace(old,new,1))
    ok=probe(orig)!=probe(mut); killed+=ok
    print(f"{'KILLED' if ok else 'SURVIVED'}: {name} orig={probe(orig)} mut={probe(mut)}")
print(f"mutation {killed}/{len(MUTS)}"); sys.exit(0 if killed==len(MUTS) else 1)
