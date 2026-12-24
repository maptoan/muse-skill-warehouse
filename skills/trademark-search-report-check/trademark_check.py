#!/usr/bin/env python3
"""Kiem bao cao tra cuu nhan hieu CSV/JSON. Chi doc, khong nop don."""
import csv, io, json, re, sys
from datetime import date
MAX_BYTES = 1024*1024
REQUIRED = ["mark","application_no","filing_date","classes","status","similarity_pct","conclusion"]
ABSOLUTE = ["chắc chắn đăng ký","bảo đảm đăng ký","đảm bảo đăng ký","100% được cấp",
            "không có rủi ro","chắc chắn được cấp"]
DEAD = ["từ chối","hủy","hết hạn","rút đơn","refused","cancelled","expired","withdrawn"]

def _classes(v):
    if isinstance(v, list): return {str(x).strip() for x in v if str(x).strip()}
    return {x.strip() for x in re.split(r"[;,\s]+", str(v or "")) if x.strip()}
def _date(v):
    try: return date.fromisoformat(str(v)[:10])
    except Exception: return None
def _band(pct):
    return "cao" if pct > 85 else ("trung" if pct >= 75 else "thap")
def _label(conclusion):
    c = str(conclusion or "").lower()
    if "cao" in c: return "cao"
    if "trung" in c: return "trung"
    if "thấp" in c or "thap" in c: return "thap"
    return None

def check(rows, target_classes=(), target_date=None):
    findings = []
    tclasses = _classes(list(target_classes))
    tdate = _date(target_date) if target_date else None
    seen = {}
    for idx, row in enumerate(rows):
        where = f"dong {idx+1} ({row.get('mark','?')})"
        for field in REQUIRED:
            v = row.get(field)
            if v is None or (isinstance(v,str) and not v.strip()):
                findings.append({"code":"MISSING_FIELD","where":where,"detail":field})
        app = str(row.get("application_no") or "").strip()
        if app:
            if app in seen:
                findings.append({"code":"DUPLICATE_APPLICATION","where":where,"detail":app})
            seen[app] = idx
        pct = row.get("similarity_pct")
        try: pct = float(pct)
        except (TypeError, ValueError): pct = None
        if row.get("similarity_pct") not in (None,"") and (pct is None or not 0 <= pct <= 100):
            findings.append({"code":"BAD_PCT","where":where,"detail":str(row.get("similarity_pct"))})
            pct = None
        label = _label(row.get("conclusion"))
        if pct is not None and label and _band(pct) != label:
            findings.append({"code":"PCT_LABEL_MISMATCH","where":where,
                             "detail":f"{pct}% thuoc dai {_band(pct)} nhung ket luan ghi {label}"})
        for phrase in ABSOLUTE:
            if phrase in str(row.get("conclusion") or "").lower():
                findings.append({"code":"ABSOLUTE_PHRASE","where":where,"detail":phrase})
        fdate = _date(row.get("filing_date")) if row.get("filing_date") else None
        if row.get("filing_date") and fdate is None:
            findings.append({"code":"BAD_DATE","where":where,"detail":str(row.get("filing_date"))})
        overlap = bool(tclasses & _classes(row.get("classes")))
        flagged = row.get("flagged_opposing") in (True, "true", "True", "1", "yes", "có")
        opposing = "đối chứng" in str(row.get("conclusion") or "").lower() or flagged
        if (tdate and fdate and fdate < tdate and overlap and pct is not None and pct >= 75
                and not flagged):
            findings.append({"code":"EARLIER_OPPOSING_NOT_FLAGGED","where":where,
                             "detail":"nop som hon dich, trung nhom, tuong tu >=75 nhung chua gan co doi chung"})
        if tdate and fdate and fdate >= tdate and "sớm hơn" in str(row.get("conclusion") or "").lower():
            findings.append({"code":"LATER_BUT_CALLED_EARLIER","where":where,"detail":str(row.get("filing_date"))})
        if opposing and tclasses and not overlap:
            findings.append({"code":"CLASS_MISMATCH","where":where,"detail":"ket luan doi chung nhung khong trung nhom nao"})
        status = str(row.get("status") or "").lower()
        if opposing and any(d in status for d in DEAD):
            findings.append({"code":"DEAD_STATUS_COUNTED","where":where,"detail":str(row.get("status"))})
    return {"rows": len(rows), "findings": findings,
            "note": "Phan tram chi la uoc luong co dieu kien theo du kien da tra; khong bao dam dang ky duoc, cong cu khong nop don."}

def load(text, filename=""):
    if filename.endswith(".json") or text.lstrip().startswith(("{","[")):
        data = json.loads(text)
        if isinstance(data, dict):
            t = data.get("target") or {}
            return data.get("rows") or [], _classes(t.get("classes")), t.get("filing_date")
        return data, set(), None
    rows = list(csv.DictReader(io.StringIO(text)))
    return rows, set(), None

def main(argv):
    args = argv[1:]
    if not args:
        print("usage: trademark_check.py <bao-cao.csv|json> [--target-classes 9,42] [--target-date YYYY-MM-DD]",file=sys.stderr); return 2
    path = args[0]; tclasses, tdate = None, None
    if "--target-classes" in args: tclasses = _classes(args[args.index("--target-classes")+1])
    if "--target-date" in args: tdate = args[args.index("--target-date")+1]
    try:
        with open(path,"rb") as fh: raw = fh.read(MAX_BYTES+1)
        if len(raw) > MAX_BYTES: raise ValueError("file qua tran 1MB")
        rows, tc, td = load(raw.decode("utf-8-sig"), path)
        print(json.dumps(check(rows, tclasses if tclasses is not None else tc,
                               tdate if tdate is not None else td),
                         ensure_ascii=False, indent=2)); return 0
    except Exception as e:
        print(json.dumps({"error":str(e)},ensure_ascii=False)); return 2

if __name__ == "__main__": raise SystemExit(main(sys.argv))
