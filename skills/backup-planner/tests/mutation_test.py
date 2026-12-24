#!/usr/bin/env python3
"""Mutation test: cấy lỗi vào logic chấm, test phải bắt được. Hoàn nguyên từ backup + so SHA."""
import hashlib
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TARGET = ROOT / "backup_planner.py"
MUTATIONS = [
    ("M1 bỏ chặn điểm 49", 'r["score"] = min(r["score"], 49)', 'r["score"] = r["score"]'),
    ("M2 nới ngưỡng sẵn sàng", "overall >= 85", "overall >= 50"),
    ("M3 bỏ trừ thiếu dự phòng", "overall = min(overall, 69)", "overall = overall"),
    ("M4 đảo kiểm ngoài nhà", 'c["location"] in ("ngoai_nha", "cloud")', 'c["location"] in ("trong_nha",)'),
    ("M5 bỏ quét bí mật", "elif isinstance(obj, str) and SECRET_RE.search(obj):",
     "elif False and isinstance(obj, str) and SECRET_RE.search(obj):"),
]


def sha(b):
    return hashlib.sha256(b).hexdigest()


def main():
    original = TARGET.read_bytes()
    killed = 0
    for name, old, new in MUTATIONS:
        text = original.decode("utf-8")
        assert old in text, f"{name}: không thấy đoạn đích"
        TARGET.write_text(text.replace(old, new, 1), encoding="utf-8")
        try:
            import os, shutil
            shutil.rmtree(ROOT / "__pycache__", ignore_errors=True)
            env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1")
            proc = subprocess.run([sys.executable, str(ROOT / "tests/test_backup_planner.py")],
                                  capture_output=True, text=True, env=env)
            status = "BỊ BẮT" if proc.returncode != 0 else "SỐNG SÓT"
            if proc.returncode != 0:
                killed += 1
            print(f"{name}: {status}")
        finally:
            TARGET.write_bytes(original)
            assert sha(TARGET.read_bytes()) == sha(original), "Hoàn nguyên lệch byte"
    print(f"Mutation bị bắt {killed}/{len(MUTATIONS)}")
    return 0 if killed == len(MUTATIONS) else 1


if __name__ == "__main__":
    sys.exit(main())
