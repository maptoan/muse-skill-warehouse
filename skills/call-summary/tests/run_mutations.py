#!/usr/bin/env python3
"""Mutation: chép skill sang thư mục tạm, đột biến script, test phải FAIL."""
import pathlib, shutil, subprocess, sys, tempfile
ROOT = pathlib.Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts" / "call_summary.py"
MUTATIONS = [('sent-true', '"sent": False', '"sent": True'), ('bo-nhan-nhap', '[NHÁP — CHƯA GỬI', '[ĐÃ GỬI'), ('bia-han', '"due": due.group(1) if due else None', '"due": due.group(1) if due else "2026-01-01"')]
def main():
    killed = 0
    for name, old, new in MUTATIONS:
        src = SCRIPT.read_text(encoding="utf-8")
        assert old in src, f"không thấy mẫu đột biến {name}"
        with tempfile.TemporaryDirectory() as td:
            dst = pathlib.Path(td) / ROOT.name
            shutil.copytree(ROOT, dst)
            p = dst / "scripts" / "call_summary.py"
            p.write_text(src.replace(old, new, 1), encoding="utf-8")
            r = subprocess.run([sys.executable, "-m", "unittest", "discover", "-s", str(dst / "tests")],
                               capture_output=True, text=True)
            ok = r.returncode != 0
            killed += ok
            print(f"{name}: {'KILLED' if ok else 'SURVIVED'}")
    print(f"mutation killed {killed}/{len(MUTATIONS)}")
    return 0 if killed == len(MUTATIONS) else 1
if __name__ == "__main__":
    sys.exit(main())
