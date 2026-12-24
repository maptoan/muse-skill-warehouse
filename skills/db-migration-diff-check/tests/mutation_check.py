import os,sys
src=open(os.path.join(os.path.dirname(__file__),"..","scripts","migcheck.py"),encoding="utf-8").read()
def load(s):
    ns={"__name__":"mut"}; exec(compile(s,"mut","exec"),ns); return ns
orig=load(src)
def codes(ns,sql): return [f["code"] for f in ns["check_sql"](sql)["findings"]]
MUTS=[("bo DROP-TABLE rule",'"DROP-TABLE"','"DROP-TABLE-X"',lambda ns: "DROP-TABLE" in codes(ns,"DROP TABLE a;")),
      ("bo NO-ROLLBACK","if not has_rollback and","if False and",lambda ns: "NO-ROLLBACK" in codes(ns,"DROP TABLE a;")),
      ("verdict luon an toan",'any(f["severity"] in ("critical","high") for f in findings) else','False else',lambda ns: ns["check_sql"]("DROP TABLE a;")["verdict"])]
killed=0
for name,old,new,probe in MUTS:
    assert old in src,name
    mut=load(src.replace(old,new,1)); ok=probe(orig)!=probe(mut); killed+=ok
    print(f"{'KILLED' if ok else 'SURVIVED'}: {name} orig={probe(orig)} mut={probe(mut)}")
print(f"mutation {killed}/{len(MUTS)}"); sys.exit(0 if killed==len(MUTS) else 1)
