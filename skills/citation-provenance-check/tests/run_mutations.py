#!/usr/bin/env python3
"""Mutation test: chép skill sang thư mục tạm, áp từng đột biến, test phải FAIL."""
import pathlib, shutil, subprocess, sys, tempfile
MUTATIONS=[('scripts/citation_check.py', 'status = "UNTRACEABLE"; reasons.append("claim không có trích dẫn")', 'reasons.append("claim không có trích dẫn")'), ('scripts/citation_check.py', 'if bad:', 'if False:'), ('scripts/citation_check.py', 'elif not any(norm(str(quote)) in s["_norm"]', 'elif False and not any(norm(str(quote)) in s["_norm"]')]
root=pathlib.Path(__file__).resolve().parents[1]
killed=0
for i,(rel,old,new) in enumerate(MUTATIONS,1):
    with tempfile.TemporaryDirectory() as td:
        dst=pathlib.Path(td)/"skill"; shutil.copytree(root,dst)
        f=dst/rel; text=f.read_text(encoding="utf-8")
        assert old in text, f"mutation {i}: không thấy mẫu {old!r}"
        f.write_text(text.replace(old,new,1),encoding="utf-8")
        r=subprocess.run([sys.executable,"-m","unittest","discover","-s",str(dst/"tests")],capture_output=True,text=True,timeout=300)
        status="KILLED" if r.returncode!=0 else "SURVIVED"
        killed+= r.returncode!=0
        print(f"mutation {i}: {status} ({old!r} -> {new!r})")
print(f"{killed}/{len(MUTATIONS)} killed")
raise SystemExit(0 if killed==len(MUTATIONS) else 1)
