#!/usr/bin/env python3
"""Mutation test: cấy lỗi vào logic, test phải bắt được. Hoàn nguyên từ bản gốc + so SHA-256."""
import hashlib, os, shutil, subprocess, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
TARGET = ROOT / "subtitle_sync.py"
TEST = ROOT / "tests/test_subtitle_sync.py"
MUTATIONS = [('M1 bỏ kiểm tốc độ đọc', 'if cps > max_cps:', 'if False and cps > max_cps:'), ('M2 bỏ kiểm chồng cue', 'elif cue["start"] < prev["end"]:', 'elif False and cue["start"] < prev["end"]:'), ('M3 khoảng lặng thành lỗi', 'issues.append(("thông tin", i, f"khoảng lặng', 'issues.append(("lỗi", i, f"khoảng lặng'), ('M4 bỏ kiểm dòng dài', 'if visible > max_line:', 'if False and visible > max_line:'), ('M5 cho ghi đè file cũ', 'if out.exists():', 'if False and out.exists():'), ('M6 cắt cue bất chấp độ dài', 'and (next_start - min_gap) - start >= 0.8):', 'and True):')]
def main():
    original = TARGET.read_bytes(); killed = 0
    for name, old, new in MUTATIONS:
        text = original.decode("utf-8")
        assert old in text, f"{name}: không thấy đoạn đích"
        TARGET.write_text(text.replace(old, new, 1), encoding="utf-8")
        try:
            shutil.rmtree(ROOT / "__pycache__", ignore_errors=True)
            env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1")
            p = subprocess.run([sys.executable, str(TEST)], capture_output=True, text=True, env=env)
            print(f"{name}: {'BỊ BẮT' if p.returncode else 'SỐNG SÓT'}")
            killed += bool(p.returncode)
        finally:
            TARGET.write_bytes(original)
            assert hashlib.sha256(TARGET.read_bytes()).hexdigest() == hashlib.sha256(original).hexdigest()
    print(f"Mutation bị bắt {killed}/{len(MUTATIONS)}")
    return 0 if killed == len(MUTATIONS) else 1
if __name__ == "__main__":
    sys.exit(main())
