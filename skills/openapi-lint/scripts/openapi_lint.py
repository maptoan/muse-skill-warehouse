#!/usr/bin/env python3
"""Lint OpenAPI JSON / YAML đơn giản, local, chỉ đọc, không network, không thực thi nội dung."""
import json, re, sys
from pathlib import Path

# --- YAML subset: map/list lồng theo indent, scalar, inline list [a,b], quoted ---
def _scalar(s):
    s=s.strip()
    if s in ("","~","null"): return None
    if s in ("true","True"): return True
    if s in ("false","False"): return False
    if s.startswith("[") and s.endswith("]"):
        inner=s[1:-1].strip(); return [_scalar(x) for x in inner.split(",")] if inner else []
    if (s.startswith('"') and s.endswith('"')) or (s.startswith("'") and s.endswith("'")): return s[1:-1]
    try: return int(s)
    except ValueError: pass
    try: return float(s)
    except ValueError: return s
def parse_yaml(text):
    lines=[]
    for raw in text.splitlines():
        if not raw.strip() or raw.lstrip().startswith("#"): continue
        if "\t" in raw[:len(raw)-len(raw.lstrip())]: raise ValueError("YAML tab indent không hỗ trợ")
        lines.append((len(raw)-len(raw.lstrip(" ")), raw.strip()))
    pos=[0]
    def parse(indent):
        if pos[0]>=len(lines): return None
        if lines[pos[0]][1].startswith("- " ) or lines[pos[0]][1]=="-":
            arr=[]
            while pos[0]<len(lines) and lines[pos[0]][0]==indent and (lines[pos[0]][1].startswith("- ") or lines[pos[0]][1]=="-"):
                rest=lines[pos[0]][1][1:].strip(); pos[0]+=1
                if not rest:
                    arr.append(parse(lines[pos[0]][0]) if pos[0]<len(lines) else None)
                elif ":" in rest and not rest.startswith(("http","'","\"")):
                    # list item là map bắt đầu ngay trên dòng '- key: val'
                    k,v=rest.split(":",1); item={}
                    item[k.strip()]=_scalar(v) if v.strip() else (parse(lines[pos[0]][0]) if pos[0]<len(lines) and lines[pos[0]][0]>indent else None)
                    if pos[0]<len(lines) and lines[pos[0]][0]>indent:
                        more=parse(lines[pos[0]][0])
                        if isinstance(more,dict): item.update(more)
                    arr.append(item)
                else: arr.append(_scalar(rest))
            return arr
        obj={}
        while pos[0]<len(lines) and lines[pos[0]][0]==indent and not lines[pos[0]][1].startswith("- "):
            s=lines[pos[0]][1]; pos[0]+=1
            if ":" not in s: raise ValueError(f"Dòng YAML không có ':': {s}")
            k,v=s.split(":",1); k=k.strip().strip("'\""); v=v.strip()
            if v: obj[k]=_scalar(v)
            elif pos[0]<len(lines) and lines[pos[0]][0]>indent: obj[k]=parse(lines[pos[0]][0])
            elif pos[0]<len(lines) and lines[pos[0]][0]==indent and lines[pos[0]][1].startswith("- "): obj[k]=parse(indent)
            else: obj[k]=None
        return obj
    return parse(lines[0][0]) if lines else {}
def load(path):
    t=Path(path).read_text(encoding="utf-8")
    if path.endswith(".json") or t.lstrip().startswith("{"): return json.loads(t)
    return parse_yaml(t)
def issue(c,m,s="error"): return {"code":c,"severity":s,"message":m}
METHODS={"get","post","put","patch","delete","head","options"}
INTERNAL=re.compile(r"(localhost|127\.0\.0\.1|10\.\d+\.\d+\.\d+|192\.168\.\d+\.\d+|172\.(1[6-9]|2\d|3[01])\.\d+\.\d+|\.internal\b|\.local\b|/internal\b|/admin\b)",re.I)
def lint(d):
    out=[]
    if not isinstance(d,dict): return [issue("ROOT","Gốc spec phải là object")]
    if "swagger" in d:
        out.append(issue("SWAGGER2",f"OpenAPI 2.0 (swagger={d.get('swagger')}): cần chuyển 3.x — definitions→components/schemas, consumes/produces→content, host/basePath→servers"))
    ver=str(d.get("openapi",""))
    if "swagger" not in d and not re.match(r"3\.[01]\.",ver): out.append(issue("VERSION",f"openapi phải 3.0.x/3.1.x, đang {ver!r}"))
    info=d.get("info") or {}
    if not info.get("title"): out.append(issue("TITLE","info.title thiếu"))
    if not info.get("version"): out.append(issue("INFO_VER","info.version thiếu"))
    for srv in d.get("servers") or []:
        url=str((srv or {}).get("url",""))
        if url.startswith("http://"): out.append(issue("HTTP","server dùng http, nên https","warning"))
        if INTERNAL.search(url): out.append(issue("INTERNAL_SERVER",f"server nội bộ lộ trong spec: {url}","warning"))
    if not d.get("servers") and "swagger" not in d: out.append(issue("SERVERS","Thiếu servers[]","warning"))
    paths=d.get("paths")
    if not isinstance(paths,dict) or not paths: out.append(issue("PATHS","Thiếu paths")); paths={}
    sec_defs=((d.get("components") or {}).get("securitySchemes") or {})
    opids={}
    for p,item in paths.items():
        if not str(p).startswith("/"): out.append(issue("PATH",f"path không bắt đầu /: {p}"))
        if INTERNAL.search(str(p)): out.append(issue("INTERNAL_PATH",f"endpoint có dấu hiệu nội bộ: {p} — xác nhận không lộ ra bản công khai","warning"))
        if not isinstance(item,dict): out.append(issue("PATH_ITEM",f"{p} không phải object")); continue
        path_params={x.get("name") for x in (item.get("parameters") or []) if isinstance(x,dict)}
        for m,op in item.items():
            if m not in METHODS: continue
            if not isinstance(op,dict): out.append(issue("OP",f"{m} {p} không phải object")); continue
            oid=op.get("operationId")
            if not oid: out.append(issue("OPID",f"{m.upper()} {p} thiếu operationId","warning"))
            elif oid in opids: out.append(issue("OPID_DUP",f"operationId trùng: {oid} ({opids[oid]} và {m} {p})"))
            else: opids[oid]=f"{m} {p}"
            if not op.get("summary") and not op.get("description"): out.append(issue("SUMMARY",f"{m.upper()} {p} thiếu summary/description","warning"))
            if op.get("deprecated"): out.append(issue("DEPRECATED",f"{m.upper()} {p} deprecated — ghi kế hoạch gỡ","warning"))
            declared=path_params|{x.get("name") for x in (op.get("parameters") or []) if isinstance(x,dict)}
            for name in re.findall(r"\{([^}]+)\}",str(p)):
                if name not in declared: out.append(issue("PATH_PARAM",f"{m.upper()} {p}: tham số {{{name}}} chưa khai parameters"))
            for prm in op.get("parameters") or []:
                if isinstance(prm,dict) and prm.get("in")=="path" and prm.get("required") is not True:
                    out.append(issue("PARAM_REQ",f"{m.upper()} {p}: path param {prm.get('name')} phải required=true"))
            resp=op.get("responses")
            if not isinstance(resp,dict) or not resp: out.append(issue("RESPONSES",f"{m.upper()} {p} thiếu responses")); continue
            codes=[str(c) for c in resp]
            if not any(c.startswith("2") or c=="default" for c in codes): out.append(issue("RESP_2XX",f"{m.upper()} {p} không có response 2xx"))
            if not any(c.startswith(("4","5")) or c=="default" for c in codes): out.append(issue("RESP_ERR",f"{m.upper()} {p} không khai response lỗi 4xx/5xx/default","warning"))
            for c,r in resp.items():
                if isinstance(r,dict) and not r.get("description") and "$ref" not in r:
                    out.append(issue("RESP_DESC",f"{m.upper()} {p} response {c} thiếu description"))
            if m in ("post","put","patch") and "requestBody" not in op and not any(isinstance(x,dict) and x.get("in")=="body" for x in op.get("parameters") or []):
                out.append(issue("REQ_BODY",f"{m.upper()} {p} không khai requestBody","warning"))
            for sec in op.get("security") or []:
                if isinstance(sec,dict):
                    for name in sec:
                        if sec_defs and name not in sec_defs: out.append(issue("SEC_UNDEF",f"{m.upper()} {p}: security '{name}' chưa định nghĩa trong components.securitySchemes"))
    if d.get("security") and not sec_defs: out.append(issue("SEC_DEFS","Có security toàn cục nhưng thiếu components.securitySchemes"))
    # $ref nội bộ trỏ tới components không tồn tại (kiểm đơn giản)
    text=json.dumps(d)
    for ref in sorted(set(re.findall(r"#/components/schemas/([A-Za-z0-9_.-]+)",text))):
        schemas=((d.get("components") or {}).get("schemas") or {})
        if ref not in schemas: out.append(issue("REF_BROKEN",f"$ref #/components/schemas/{ref} không tồn tại"))
    if re.search(r"(api[_-]?key|password|secret)\s*[:=]\s*['\"][^'\"]{8,}",text,re.I):
        out.append(issue("SECRET_LIKE","Spec chứa chuỗi giống secret gán cứng — gỡ, chỉ để placeholder"))
    return out
def main(argv):
    if len(argv)!=2: print("Dùng: openapi_lint.py <spec.json|spec.yaml>"); return 2
    try: d=load(argv[1])
    except Exception as ex: print(json.dumps({"ok":False,"issues":[issue("PARSE",str(ex))]},ensure_ascii=False,indent=2)); return 1
    iss=lint(d); errs=[x for x in iss if x["severity"]=="error"]
    print(json.dumps({"ok":not errs,"errors":len(errs),"warnings":len(iss)-len(errs),"issues":iss},ensure_ascii=False,indent=2))
    return 0 if not errs else 1
if __name__=="__main__": raise SystemExit(main(sys.argv))
