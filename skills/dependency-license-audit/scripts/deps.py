#!/usr/bin/env python3
"""Audit dependency/license tu lockfile local. Khong cai, khong network, khong tra lo hong."""
import json, re, sys

PERMISSIVE={"MIT","ISC","BSD-2-CLAUSE","BSD-3-CLAUSE","APACHE-2.0","UNLICENSE","CC0-1.0","0BSD","ZLIB","PYTHON-2.0"}
COPYLEFT_STRONG={"GPL-2.0","GPL-3.0","AGPL-3.0","GPL-2.0-ONLY","GPL-3.0-ONLY","AGPL-3.0-ONLY"}
COPYLEFT_WEAK={"LGPL-2.1","LGPL-3.0","MPL-2.0","EPL-2.0","LGPL-3.0-ONLY"}

def classify(lic):
    if not lic: return "unknown"
    u=str(lic).strip().upper()
    # bieu thuc OR: lay nhanh permissive neu co; AND: lay nhanh chat nhat
    if " OR " in u:
        parts=[classify(p.strip("() ")) for p in u.split(" OR ")]
        return "permissive" if "permissive" in parts else parts[0]
    if " AND " in u:
        parts=[classify(p.strip("() ")) for p in u.split(" AND ")]
        for lvl in ("copyleft-strong","copyleft-weak","unknown"):
            if lvl in parts: return lvl
        return "permissive"
    if u in PERMISSIVE: return "permissive"
    if u in COPYLEFT_STRONG or u.startswith("GPL") or u.startswith("AGPL"): return "copyleft-strong"
    if u in COPYLEFT_WEAK or u.startswith("LGPL") or u.startswith("MPL"): return "copyleft-weak"
    return "unknown"

def audit_entries(entries):
    out=[]; versions={}
    for e in entries:
        cls=classify(e.get("license")); flags=[]
        if cls=="unknown": flags.append("license-khong-ro-can-kiem-tay")
        if cls=="copyleft-strong": flags.append("copyleft-manh-can-ra-phap-ly")
        if cls=="copyleft-weak": flags.append("copyleft-yeu-can-ra-dieu-kien")
        if e.get("unpinned"): flags.append("chua-ghim-phien-ban")
        if e.get("source_kind") in ("git","url","file"): flags.append(f"nguon-{e['source_kind']}-ngoai-registry")
        versions.setdefault(e["name"],set()).add(e.get("version"))
        out.append({**e,"license_class":cls,"flags":flags,"vuln":"not_checked_offline"})
    dup={k:sorted(v) for k,v in versions.items() if len(v)>1}
    return {"count":len(out),"entries":out,"duplicate_versions":dup,
            "summary":{c:sum(1 for e in out if e["license_class"]==c)
                       for c in ("permissive","copyleft-strong","copyleft-weak","unknown")},
            "note":"Khong tra lo hong truc tuyen; vuln=not_checked_offline. Khong cai them goi nao."}

def parse_package_lock(data):
    entries=[]
    pkgs=data.get("packages")
    if isinstance(pkgs,dict):  # lockfile v2/v3
        for path,info in pkgs.items():
            if not path or not isinstance(info,dict): continue
            name=info.get("name") or path.split("node_modules/")[-1]
            resolved=str(info.get("resolved",""))
            kind="git" if resolved.startswith("git+") else ("url" if resolved.startswith("http") and "registry" not in resolved else None)
            entries.append({"name":name,"version":info.get("version"),"license":info.get("license"),
                            "unpinned":not info.get("version"),"source_kind":kind})
    deps=data.get("dependencies")
    if isinstance(deps,dict) and not entries:  # v1
        for name,info in deps.items():
            if isinstance(info,dict):
                entries.append({"name":name,"version":info.get("version"),"license":info.get("license"),
                                "unpinned":not info.get("version"),"source_kind":None})
    return entries

def parse_requirements(text):
    entries=[]
    for line in text.splitlines():
        line=line.strip()
        if not line or line.startswith("#") or line.startswith("-"): continue
        if line.startswith(("git+","http://","https://")):
            entries.append({"name":line,"version":None,"license":None,"unpinned":True,
                            "source_kind":"git" if line.startswith("git+") else "url"}); continue
        m=re.match(r"([A-Za-z0-9_.-]+)(?:\[[^\]]*\])?\s*(==|>=|<=|~=|>|<)?\s*([^;\s]*)",line)
        if m:
            entries.append({"name":m.group(1),"version":m.group(3) or None,"license":None,
                            "unpinned":m.group(2)!="==","source_kind":None})
    return entries

def main(argv):
    if len(argv)!=2: print("dung: deps.py <package-lock.json|requirements.txt>"); return 2
    path=argv[1]
    if path.endswith(".json"): entries=parse_package_lock(json.load(open(path,encoding="utf-8")))
    else: entries=parse_requirements(open(path,encoding="utf-8").read())
    print(json.dumps(audit_entries(entries),ensure_ascii=False,indent=2)); return 0
if __name__=="__main__": sys.exit(main(sys.argv))
