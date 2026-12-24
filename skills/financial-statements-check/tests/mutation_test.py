#!/usr/bin/env python3
"""Mutation test: đột biến script trong bản sao tạm, bộ test phải đỏ.
Hoàn nguyên bằng cách xoá bản sao tạm; không sửa file thật, không git checkout."""
import shutil, subprocess, sys, tempfile
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts" / 'financial_check.py'
MUTATIONS = [('variance-threshold', 'DEFAULT_VARIANCE_PCT = Decimal("10")', 'DEFAULT_VARIANCE_PCT = Decimal("99")'), ('identity-tolerance', 'IDENTITY_TOLERANCE_PCT = Decimal("0.5")', 'IDENTITY_TOLERANCE_PCT = Decimal("99")'), ('balance-formula', 'assets - (liab + equity)', 'assets - (liab - equity)'), ('variance-sign', 'diff / abs(ov)', 'diff / ov'), ('current-ratio-swap', 'v("current_assets"), v("current_liabilities")', 'v("current_liabilities"), v("current_assets")'), ('duplicate-row-off', 'if key in seen:', 'if False and key in seen:')]

def run_tests(tree):
    return subprocess.run([sys.executable, "-m", "unittest", "discover", "-s", "tests"],
                          cwd=tree, capture_output=True, text=True).returncode

def main():
    original = SCRIPT.read_text(encoding="utf-8")
    killed = 0
    for name, old, new in MUTATIONS:
        if original.count(old) != 1:
            print(f"SKIP {name}: mẫu không duy nhất ({original.count(old)})"); continue
        with tempfile.TemporaryDirectory() as td:
            tree = Path(td) / "skill"
            shutil.copytree(ROOT, tree, ignore=shutil.ignore_patterns("__pycache__"))
            target = tree / "scripts" / 'financial_check.py'
            target.write_text(original.replace(old, new), encoding="utf-8")
            rc = run_tests(tree)
        status = "KILLED" if rc != 0 else "SURVIVED"
        killed += rc != 0
        print(f"{status} {name}")
    print(f"Mutation: {killed}/{len(MUTATIONS)} bị bắt")
    return 0 if killed == len(MUTATIONS) else 1

if __name__ == "__main__":
    raise SystemExit(main())
