#!/usr/bin/env python3
"""Kiểm tra bản thiết kế REST API dạng JSON, local, chỉ đọc. Stdlib only."""
import json, re, sys
from pathlib import Path

METHODS={"GET","POST","PUT","PATCH","DELETE"}
VERBS={"get","create","update","delete","fetch","list","remove","add","edit","do","process","handle"}
def issue(code,msg,sev="error"): return {"code":code,"severity":sev,"message":msg}
def check(d):
    out=[]
    if not isinstance(d,dict): return [issue("ROOT","Gốc phải là object JSON")]
    if not d.get("name"): out.append(issue("NAME","Thiếu name"))
    ver=str(d.get("version",""))
    if not re.fullmatch(r"v\d+",ver): out.append(issue("VERSION","version phải dạng v1/v2 (versioning rõ)"))
    if not d.get("base_path"): out.append(issue("BASE","Thiếu base_path"))
    elif ver and f"/{ver}" not in str(d["base_path"]) and d.get("versioning") not in ("header","media-type"):
        out.append(issue("VERSION_PATH","base_path không chứa version và không khai versioning header/media-type","warning"))
    err=d.get("error_format") or {}
    for f in ("code","message"):
        if f not in err: out.append(issue("ERROR_FORMAT",f"error_format thiếu {f}"))
    if "request_id" not in err: out.append(issue("ERROR_RID","error_format nên có request_id","warning"))
    pg=d.get("pagination") or {}
    if pg.get("style") not in ("cursor","offset"): out.append(issue("PAGINATION","pagination.style phải cursor/offset"))
    if isinstance(pg.get("max_page_size"),bool) or not isinstance(pg.get("max_page_size"),int) or pg.get("max_page_size",0)<=0 or pg.get("max_page_size",9999)>1000:
        out.append(issue("PAGE_SIZE","max_page_size phải 1..1000"))
    rl=d.get("rate_limit") or {}
    if not rl: out.append(issue("RATE_LIMIT","Thiếu rate_limit"))
    else:
        if not rl.get("limit"): out.append(issue("RATE_LIMIT","rate_limit thiếu limit"))
        if rl.get("headers") is not True: out.append(issue("RATE_HEADERS","rate_limit nên trả header (headers=true)","warning"))
        if rl.get("status") not in (429,None): out.append(issue("RATE_STATUS","Quá giới hạn phải 429"))
    if d.get("auth") not in ("bearer","api-key","oauth2","session","none-public"):
        out.append(issue("AUTH","auth phải khai rõ: bearer/api-key/oauth2/session/none-public"))
    eps=d.get("endpoints")
    if not isinstance(eps,list) or not eps: out.append(issue("ENDPOINTS","Thiếu endpoints[]")); eps=[]
    seen=set()
    for i,e in enumerate(eps):
        if not isinstance(e,dict): out.append(issue("EP_TYPE",f"endpoints[{i}] không phải object")); continue
        m=str(e.get("method","")).upper(); p=str(e.get("path",""))
        if m not in METHODS: out.append(issue("METHOD",f"{p}: method không hợp lệ {m!r}"))
        if not p.startswith("/"): out.append(issue("PATH",f"path phải bắt đầu /: {p!r}"))
        if (m,p) in seen: out.append(issue("DUP",f"Trùng endpoint {m} {p}"))
        seen.add((m,p))
        segs=[s for s in p.split("/") if s and not s.startswith("{")]
        for s in segs:
            if "_" in s: out.append(issue("SNAKE",f"{p}: segment dùng snake_case, nên kebab-case","warning"))
            if s.lower() in VERBS: out.append(issue("VERB_PATH",f"{p}: segment '{s}' là động từ, resource nên danh từ"))
            if s!=s.lower(): out.append(issue("CASE",f"{p}: segment nên chữ thường","warning"))
        # resource chính (segment tĩnh đầu tiên sau version) nên số nhiều, trừ singleton khai báo
        res=[s for s in segs if not re.fullmatch(r"v\d+",s)]
        if res and not res[0].endswith("s") and not e.get("singleton"):
            out.append(issue("PLURAL",f"{p}: resource '{res[0]}' nên số nhiều (hoặc khai singleton)"))
        st=e.get("status")
        if not isinstance(st,int): out.append(issue("STATUS",f"{m} {p}: thiếu status thành công"))
        else:
            if m=="POST" and e.get("creates") and st!=201: out.append(issue("STATUS_POST",f"POST tạo mới {p} nên 201, đang {st}"))
            if m=="DELETE" and st not in (200,204): out.append(issue("STATUS_DEL",f"DELETE {p} nên 200/204"))
            if m=="GET" and st!=200: out.append(issue("STATUS_GET",f"GET {p} nên 200"))
            if st>=400: out.append(issue("STATUS_ERR",f"{m} {p}: status thành công không được >=400"))
        errs=e.get("errors") or []
        if not errs: out.append(issue("EP_ERRORS",f"{m} {p}: chưa khai errors[]","warning"))
        for x in errs:
            if not isinstance(x,int) or not (400<=x<=599): out.append(issue("ERR_CODE",f"{m} {p}: mã lỗi không hợp lệ {x!r}"))
        if "{" in p and m in ("GET","PUT","PATCH","DELETE") and 404 not in errs:
            out.append(issue("ERR_404",f"{m} {p}: có id trong path nên khai 404"))
        if m in ("POST","PUT","PATCH") and e.get("idempotent") is None and m!="PUT":
            out.append(issue("IDEMPOTENCY",f"{m} {p}: khai idempotent true/false (POST nên hỗ trợ Idempotency-Key)","warning"))
        if m=="GET" and e.get("collection") and not e.get("paginated"):
            out.append(issue("COLLECTION_PAGE",f"GET collection {p} phải paginated=true"))
        if e.get("public") and d.get("auth") not in ("none-public",None) and not e.get("auth_note"):
            out.append(issue("PUBLIC_AUTH",f"{m} {p} public nhưng API có auth, cần auth_note","warning"))
    return out
def main(argv):
    if len(argv)!=2: print("Dùng: api_design_check.py <design.json>"); return 2
    try: d=json.loads(Path(argv[1]).read_text(encoding="utf-8"))
    except Exception as ex: print(json.dumps({"ok":False,"issues":[issue("PARSE",str(ex))]},ensure_ascii=False,indent=2)); return 1
    iss=check(d); errs=[x for x in iss if x["severity"]=="error"]
    print(json.dumps({"ok":not errs,"errors":len(errs),"warnings":len(iss)-len(errs),"issues":iss},ensure_ascii=False,indent=2))
    return 0 if not errs else 1
if __name__=="__main__": raise SystemExit(main(sys.argv))
