#!/usr/bin/env python3
"""Mutation: chép skill sang thư mục tạm, đột biến script, test phải FAIL."""
import pathlib, shutil, subprocess, sys, tempfile
ROOT = pathlib.Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts" / "meeting_actions.py"
MUTATIONS = [('tre-thanh-open', 'status = "overdue"', 'status = "open"'), ('bia-han', '"due": due.isoformat() if due else None', '"due": due.isoformat() if due else "2026-01-01"'), ('bo-co-thieu-chu', 'flags.append("THIEU_CHU")', 'pass')]
def main():
    killed = 0
    for name, old, new in MUTATIONS:
        src = SCRIPT.read_text(encoding="utf-8")
        assert old in src, f"không thấy mẫu đột biến {name}"
        with tempfile.TemporaryDirectory() as td:
            dst = pathlib.Path(td) / ROOT.name
            shutil.copytree(ROOT, dst)
            p = dst / "scripts" / "meeting_actions.py"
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
