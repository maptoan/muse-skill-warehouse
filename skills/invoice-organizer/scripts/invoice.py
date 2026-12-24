#!/usr/bin/env python3
"""Trích hóa đơn từ text/CSV khai báo, ĐỀ XUẤT tên + phân loại. KHÔNG rename/di chuyển file."""
import csv, json, re, sys, unicodedata

CATEGORIES=[("dien-nuoc",["dien luc","evn","cap nuoc","tien dien","tien nuoc"]),
            ("van-phong",["van phong pham","giay in","muc in"]),
            ("di-chuyen",["taxi","grab","xang","ve may bay"]),
            ("phan-mem",["phan mem","license","subscription","dang ky dich vu"]),
            ("thuc-pham",["nha hang","an uong","thuc pham"])]

def norm(s):
    s=unicodedata.normalize("NFKD",s or "")
    s="".join(c for c in s if not unicodedata.combining(c))
    return s.lower().replace("đ","d")

def parse_amount(text):
    m=re.search(r"(?:tong|thanh tien|amount|total)[^0-9]{0,20}([0-9][0-9.,\s]*)",norm(text))
    if not m:
        m=re.search(r"([0-9]{1,3}(?:[.,][0-9]{3})+)\s*(?:vnd|dong|d\b)",norm(text))
    if not m: return None
    digits=re.sub(r"[^0-9]","",m.group(1))
    return int(digits) if digits else None

def parse_date(text):
    m=re.search(r"\b(\d{4})-(\d{2})-(\d{2})\b",text)
    if m: return f"{m.group(1)}-{m.group(2)}-{m.group(3)}"
    m=re.search(r"\b(\d{1,2})[/-](\d{1,2})[/-](\d{4})\b",text)
    if m:
        d,mo,y=int(m.group(1)),int(m.group(2)),m.group(3)
        if 1<=d<=31 and 1<=mo<=12: return f"{y}-{mo:02d}-{d:02d}"
    return None

def parse_vendor(text):
    m=re.search(r"(?:nha cung cap|vendor|don vi ban|cong ty)[:\s]+(.+)",text,re.I)
    if m: return m.group(1).strip().splitlines()[0][:80]
    return None

def parse_number(text):
    m=re.search(r"(?:so hoa don|invoice(?: no)?|so hd)[:#\s]*([A-Za-z0-9/-]+)",text,re.I)
    return m.group(1) if m else None

def categorize(text):
    t=norm(text)
    for cat,keys in CATEGORIES:
        if any(k in t for k in keys): return cat
    return "khac"

def slug(s):
    s=re.sub(r"[^a-z0-9]+","-",norm(s or "khong-ro")).strip("-")
    return s[:40] or "khong-ro"

def propose(text,ext=".pdf"):
    date=parse_date(text); amount=parse_amount(text); vendor=parse_vendor(text)
    flags=[]
    if not date: flags.append("thieu-ngay")
    if amount is None: flags.append("thieu-so-tien")
    if not vendor: flags.append("thieu-nha-cung-cap")
    ext=ext if re.fullmatch(r"\.[a-z0-9]{1,5}",ext or "") else ".pdf"
    name=f"{date or '0000-00-00'}_{slug(vendor)}_{amount if amount is not None else 'chua-ro'}{ext}"
    return {"date":date,"amount_vnd":amount,"vendor":vendor,"invoice_no":parse_number(text),
            "category":categorize(text),"proposed_name":name,"flags":flags,
            "action":"PROPOSAL_ONLY","needs_approval_before_rename":True}

def propose_csv(path):
    out=[]; seen={}
    with open(path,newline="",encoding="utf-8-sig") as f:
        for row in csv.DictReader(f):
            text=" ".join(str(v) for v in row.values() if v)
            p=propose(text)
            key=(p["invoice_no"],p["amount_vnd"],p["date"])
            if p["invoice_no"] and key in seen: p["flags"].append("trung-lap-nghi-van")
            seen[key]=True; out.append(p)
    return out

def main(argv):
    if len(argv)!=2: print("dùng: invoice.py <file.txt|.csv>"); return 2
    if argv[1].endswith(".csv"): out=propose_csv(argv[1])
    else: out=[propose(open(argv[1],encoding="utf-8").read())]
    print(json.dumps(out,ensure_ascii=False,indent=2)); return 0
if __name__=="__main__": sys.exit(main(sys.argv))
