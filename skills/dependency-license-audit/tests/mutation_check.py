import os,sys
src=open(os.path.join(os.path.dirname(__file__),"..","scripts","deps.py"),encoding="utf-8").read()
def load(s):
    ns={"__name__":"mut"}; exec(compile(s,"mut","exec"),ns); return ns
orig=load(src)
MUTS=[("GPL thanh permissive","u.startswith(\"GPL\")","False and u.startswith(\"GPL\")",lambda ns: ns["classify"]("GPL-9.9")),
      ("unknown thanh permissive","if not lic: return \"unknown\"","if not lic: return \"permissive\"",lambda ns: ns["classify"](None)),
      ("ghim phien ban dao","m.group(2)!=\"==\"","m.group(2)==\"==\"",lambda ns: ns["parse_requirements"]("abc==1.0")[0]["unpinned"])]
killed=0
for name,old,new,probe in MUTS:
    assert old in src,name
    mut=load(src.replace(old,new,1)); ok=probe(orig)!=probe(mut); killed+=ok
    print(f"{'KILLED' if ok else 'SURVIVED'}: {name} orig={probe(orig)} mut={probe(mut)}")
print(f"mutation {killed}/{len(MUTS)}"); sys.exit(0 if killed==len(MUTS) else 1)
