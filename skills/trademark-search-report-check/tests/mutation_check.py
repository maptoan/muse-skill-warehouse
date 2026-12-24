#!/usr/bin/env python3
"""Mutation check: sao chep skill sang thu muc tam, ap dot bien, ky vong test FAIL."""
import pathlib, shutil, subprocess, sys, tempfile
MUTATIONS = [('bo-doi-chung-som', 'trademark_check.py', 'and not flagged):', 'and False):'), ('bo-khop-dai-pct', 'trademark_check.py', 'if pct is not None and label and _band(pct) != label:', 'if False:'), ('bo-trung-so-don', 'trademark_check.py', 'if app in seen:', 'if False:')]
SRC = pathlib.Path(__file__).resolve().parents[1]
def run():
    killed = 0
    for name, fname, old, new in MUTATIONS:
        with tempfile.TemporaryDirectory() as td:
            dst = pathlib.Path(td) / "skill"
            shutil.copytree(SRC, dst, ignore=shutil.ignore_patterns("__pycache__"))
            p = dst / fname
            text = p.read_text(encoding="utf-8")
            if old not in text:
                print(f"{name}: KHONG TIM THAY DIEM DOT BIEN"); continue
            p.write_text(text.replace(old, new, 1), encoding="utf-8")
            r = subprocess.run([sys.executable, "-m", "unittest", "discover", "-s", "tests"],
                               cwd=dst, capture_output=True, text=True, timeout=120)
            ok = r.returncode != 0
            killed += ok
            print(f"{name}: {'KILLED' if ok else 'SURVIVED'}")
    print(f"KILLED {killed}/{len(MUTATIONS)}")
    return 0 if killed == len(MUTATIONS) else 1
if __name__ == "__main__": raise SystemExit(run())
