#!/usr/bin/env python3
"""So SQL/migration text, canh bao pha huy/khoa bang/thieu rollback. Chi-doc, khong chay SQL."""
import json, re, sys

def strip_comments(sql):
    sql=re.sub(r"--[^\n]*","",sql)
    return re.sub(r"/\*.*?\*/","",sql,flags=re.S)

def split_statements(sql):
    return [s.strip() for s in strip_comments(sql).split(";") if s.strip()]

RULES=[
 ("DROP-TABLE","critical",r"\bDROP\s+TABLE\b","xoa bang: mat du lieu khong hoi phuc neu khong backup"),
 ("DROP-COLUMN","critical",r"\bDROP\s+COLUMN\b","xoa cot: mat du lieu cot"),
 ("DROP-DATABASE","critical",r"\bDROP\s+(DATABASE|SCHEMA)\b","xoa database/schema"),
 ("TRUNCATE","critical",r"\bTRUNCATE\b","xoa sach du lieu bang"),
 ("DELETE-NO-WHERE","high",r"^\s*DELETE\s+FROM\s+\w+\s*$","DELETE khong WHERE: xoa toan bang"),
 ("UPDATE-NO-WHERE","high",r"^\s*UPDATE\s+\w+\s+SET\b(?!.*\bWHERE\b)","UPDATE khong WHERE: sua toan bang"),
 ("RENAME","medium",r"\bRENAME\s+(TO|COLUMN)\b|\bALTER\s+TABLE\s+\w+\s+RENAME\b","doi ten: code cu co the gay"),
 ("NOT-NULL-NO-DEFAULT","high",r"ADD\s+COLUMN\s+\w+[^;]*\bNOT\s+NULL\b(?!.*\bDEFAULT\b)","them cot NOT NULL khong DEFAULT: bang co du lieu se loi/khoa"),
 ("INDEX-NO-CONCURRENT","medium",r"CREATE\s+(UNIQUE\s+)?INDEX\b(?!.*\bCONCURRENTLY\b)","tao index khong CONCURRENTLY: co the khoa ghi (Postgres)"),
 ("TYPE-CHANGE","medium",r"ALTER\s+COLUMN\s+\w+\s+(SET\s+DATA\s+)?TYPE\b","doi kieu cot: kiem tra ep kieu/mat du lieu"),
 ("ADD-CONSTRAINT","low",r"ADD\s+CONSTRAINT\b","them rang buoc: du lieu cu co the vi pham"),
 ("GRANT-ALL","high",r"\bGRANT\s+ALL\b","cap quyen ALL: ra lai pham vi quyen"),
]

def check_sql(sql, has_rollback=None):
    stmts=split_statements(sql); findings=[]
    for i,st in enumerate(stmts):
        for code,sev,pat,msg in RULES:
            if re.search(pat,st,re.I|re.S):
                findings.append({"statement_index":i,"code":code,"severity":sev,"message":msg,
                                 "excerpt":re.sub(r"\s+"," ",st)[:120]})
    if has_rollback is None:
        has_rollback=bool(re.search(r"\b(down|rollback)\b",sql,re.I))
    if not has_rollback and any(f["severity"] in ("critical","high") for f in findings):
        findings.append({"statement_index":None,"code":"NO-ROLLBACK","severity":"high",
                         "message":"co thay doi nguy hiem nhung khong thay rollback/down kem theo","excerpt":""})
    sev_order={"critical":0,"high":1,"medium":2,"low":3}
    findings.sort(key=lambda f:sev_order[f["severity"]])
    return {"statements":len(stmts),"findings":findings,"has_rollback":has_rollback,
            "verdict":"CAN-RA-KY" if any(f["severity"] in ("critical","high") for f in findings) else "KHONG-THAY-NGUY-HIEM-RO",
            "note":"Chi ra soat text; khong chay SQL, khong ket noi DB."}

def diff_schemas(before,after):
    def tables(sql):
        return set(x.lower() for x in re.findall(r"CREATE\s+TABLE\s+(?:IF\s+NOT\s+EXISTS\s+)?(\w+)",sql,re.I))
    b,a=tables(before),tables(after)
    return {"tables_added":sorted(a-b),"tables_removed":sorted(b-a),
            "flags":["bang-bi-xoa-khoi-schema:"+t for t in sorted(b-a)]}

def main(argv):
    if len(argv) not in (2,3): print("dung: migcheck.py <migration.sql> [rollback.sql]"); return 2
    sql=open(argv[1],encoding="utf-8").read()
    has_rb=None
    if len(argv)==3:
        rb=open(argv[2],encoding="utf-8").read(); has_rb=bool(rb.strip())
    print(json.dumps(check_sql(sql,has_rollback=has_rb),ensure_ascii=False,indent=2)); return 0
if __name__=="__main__": sys.exit(main(sys.argv))
