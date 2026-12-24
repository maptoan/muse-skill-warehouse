#!/usr/bin/env python3
"""Biên bản họp -> việc/chủ/hạn + cảnh báo trễ theo ngày khai (--today).
Thiếu chủ/hạn thì để trống và gắn cờ, tuyệt đối không bịa."""
import argparse, json, re, sys
from datetime import date, datetime

SECRET_RE = re.compile(r"(AIza[0-9A-Za-z_\-]{10,}|sk-[A-Za-z0-9]{16,}|ghp_[A-Za-z0-9]{16,})")
CHECK_RE = re.compile(r"^[-*]\s*\[[ xX]\]\s*(.+)$")
OWNER_RE = re.compile(r"(?:chủ|phụ trách|owner)\s*[:：]\s*([^,;\)]+)", re.I)
DUE_LABEL_RE = re.compile(r"(?:hạn|deadline|due)\s*[:：]?\s*(\d{1,2}/\d{1,2}/\d{4}|\d{4}-\d{2}-\d{2})", re.I)
DUE_FREE_RE = re.compile(r"(?:trước|vào ngày|ngày)\s+(\d{1,2}/\d{1,2}/\d{4}|\d{4}-\d{2}-\d{2})", re.I)
ASSIGN_RE = re.compile(r"^([A-ZÀ-Ỹ][\wÀ-ỹ]+(?:\s+[A-ZÀ-Ỹ][\wÀ-ỹ]+)?)\s+(?:sẽ|phụ trách|cần)\s+(.+)$")
DONE_RE = re.compile(r"\[[xX]\]|\(đã xong\)|\(done\)", re.I)

def parse_date(s):
    for fmt in ("%d/%m/%Y", "%Y-%m-%d"):
        try:
            return datetime.strptime(s, fmt).date()
        except ValueError:
            continue
    return None

def extract(text, today):
    items, warnings = [], []
    for i, raw in enumerate(text.splitlines(), 1):
        line = raw.strip()
        if not line:
            continue
        if SECRET_RE.search(line):
            warnings.append({"line": i, "code": "SECRET_LIKE", "message": "Dòng giống secret — đã loại."})
            continue
        m = CHECK_RE.match(line)
        body = m.group(1).strip() if m else None
        owner = None
        if body is None:
            am = ASSIGN_RE.match(line)
            if am and not line.endswith("?"):
                owner, body = am.group(1).strip(), line
            else:
                continue
        om = OWNER_RE.search(body)
        if om:
            owner = om.group(1).strip()
        dm = DUE_LABEL_RE.search(body) or DUE_FREE_RE.search(body)
        due = parse_date(dm.group(1)) if dm else None
        flags = []
        if not owner:
            flags.append("THIEU_CHU")
        if due is None:
            flags.append("THIEU_HAN")
        done = bool(DONE_RE.search(line))
        status = "done" if done else "open"
        if not done and due is not None:
            if due < today:
                status = "overdue"; flags.append("TRE_HAN")
            elif (due - today).days <= 3:
                status = "due_soon"; flags.append("SAP_HAN")
        task = re.sub(r"\((?:chủ|phụ trách|owner|hạn|deadline|due)[^)]*\)", "", body, flags=re.I).strip(" ,;")
        items.append({"task": task, "owner": owner, "due": due.isoformat() if due else None,
                      "status": status, "flags": flags, "line": i})
    return {"today": today.isoformat(), "items": items, "warnings": warnings,
            "counts": {"total": len(items),
                       "overdue": sum(1 for x in items if x["status"] == "overdue"),
                       "due_soon": sum(1 for x in items if x["status"] == "due_soon"),
                       "missing_owner": sum(1 for x in items if "THIEU_CHU" in x["flags"]),
                       "missing_due": sum(1 for x in items if "THIEU_HAN" in x["flags"])}}

def main(argv=None):
    p = argparse.ArgumentParser(description="Trích việc/chủ/hạn từ biên bản họp.")
    p.add_argument("file")
    p.add_argument("--today", required=True, help="Ngày đối chiếu YYYY-MM-DD (khai tường minh).")
    a = p.parse_args(argv)
    today = parse_date(a.today)
    if today is None:
        print(json.dumps({"error": "today không hợp lệ, cần YYYY-MM-DD"}, ensure_ascii=False))
        return 2
    with open(a.file, encoding="utf-8") as f:
        print(json.dumps(extract(f.read(), today), ensure_ascii=False, indent=2))
    return 0

if __name__ == "__main__":
    sys.exit(main())
