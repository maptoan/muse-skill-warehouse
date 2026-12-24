#!/usr/bin/env python3
"""Mutation check: sao chep skill sang thu muc tam, ap dot bien, ky vong test FAIL."""
import pathlib, shutil, subprocess, sys, tempfile
MUTATIONS = [('bo-so-trong-doan-sua', 'docx_compare.py', '"numbers_new": _numbers(news[k])', '"numbers_new": []'), ('bo-tu-choi-doctype', 'docx_compare.py', 'if b"<!DOCTYPE" in raw or b"<!ENTITY" in raw:', 'if False:'), ('dao-xoa-thanh-them', 'docx_compare.py', 'removed.extend(olds[pairs:]); added.extend(news[pairs:])', 'added.extend(olds[pairs:]); removed.extend(news[pairs:])')]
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
