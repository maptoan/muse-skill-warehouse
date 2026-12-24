#!/usr/bin/env python3
"""Mutation test: cấy lỗi vào logic, test phải bắt được. Hoàn nguyên từ bản gốc + so SHA-256."""
import hashlib, os, shutil, subprocess, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
TARGET = ROOT / "code_review_gate.py"
TEST = ROOT / "tests/test_code_review_gate.py"
MUTATIONS = [('M1 bỏ chặn bí mật', 'blockers.append(f"{path}: dòng thêm chứa {label}', 'warnings.append(f"{path}: dòng thêm chứa {label}'), ('M2 bỏ chặn test hỏng', 'elif ev["failed"]:', 'elif False and ev["failed"]:'), ('M3 thiếu bằng chứng vẫn ĐẠT', 'warnings.append("Chưa có bằng chứng test', 'notes.append("Chưa có bằng chứng test'), ('M4 bỏ dấu hiệu kiến trúc', 'arch.append(label)', 'pass  # arch.append(label)'), ('M5 cho ghi đè file cũ', 'if p.exists():', 'if False and p.exists():'), ('M6 diff hỏng vẫn qua', 'blockers.append("Không nhận diện được diff', 'notes.append("Không nhận diện được diff')]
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
