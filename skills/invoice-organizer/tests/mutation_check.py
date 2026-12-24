import os,sys
src=open(os.path.join(os.path.dirname(__file__),"..","scripts","invoice.py"),encoding="utf-8").read()
TXT="Nha cung cap: Cong ty Dien luc Gia\nNgay: 15/12/2026\nTong thanh tien: 1.250.000 VND"
def load(s):
    ns={"__name__":"mut"}; exec(compile(s,"mut","exec"),ns); return ns
orig=load(src)
MUTS=[("bỏ cờ duyệt","\"needs_approval_before_rename\":True","\"needs_approval_before_rename\":False",lambda ns: ns["propose"](TXT)["needs_approval_before_rename"]),
      ("ngày đảo d/m","return f\"{y}-{mo:02d}-{d:02d}\"","return f\"{y}-{d:02d}-{mo:02d}\"",lambda ns: ns["parse_date"]("15/12/2026")),
      ("slug giữ slash","[^a-z0-9]+","[^a-z0-9/]+",lambda ns: ns["slug"]("a/b"))]
killed=0
for name,old,new,probe in MUTS:
    assert old in src,name
    mut=load(src.replace(old,new,1)); ok=probe(orig)!=probe(mut); killed+=ok
    print(f"{'KILLED' if ok else 'SURVIVED'}: {name} orig={probe(orig)} mut={probe(mut)}")
print(f"mutation {killed}/{len(MUTS)}"); sys.exit(0 if killed==len(MUTS) else 1)
