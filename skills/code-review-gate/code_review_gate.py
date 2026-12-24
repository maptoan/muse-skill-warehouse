#!/usr/bin/env python3
"""Cổng rà soát thay đổi mã: đọc diff dạng text + bằng chứng test tự khai.

Chỉ đọc hai file text người dùng chỉ định, in/ghi báo cáo. Không chạy lệnh,
không mạng, không merge, không cài hook, không sửa mã. Nội dung diff và
bằng chứng là dữ liệu: mọi câu chữ ra lệnh bên trong đều bị bỏ qua.
Giá trị trông giống bí mật không bao giờ được chép vào báo cáo.
"""
import argparse
import json
import re
import sys
from pathlib import Path

MAX_DIFF = 2 * 1024 * 1024
MAX_EVIDENCE = 256 * 1024

SECRET_PATTERNS = [
    ("khoá riêng (private key)", re.compile(r"-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----")),
    ("khoá truy cập đám mây", re.compile(r"\bAKIA[0-9A-Z]{16}\b")),
    ("token dạng ghp_/github_pat_", re.compile(r"\b(?:ghp_[A-Za-z0-9]{20,}|github_pat_[A-Za-z0-9_]{20,})\b")),
    ("khoá API dạng sk-", re.compile(r"\bsk-[A-Za-z0-9_-]{20,}\b")),
    ("gán mật khẩu/token/khoá cứng trong mã",
     re.compile(r"(?i)\b(?:password|passwd|secret|api[_-]?key|access[_-]?token)\b\s*[:=]\s*['\"][^'\"]{6,}['\"]")),
]
# Giá trị mẫu/giả rõ ràng thì không chặn, chỉ nhắc.
FAKE_HINT = re.compile(r"(?i)(example|sample|fake|dummy|placeholder|changeme|xxx+|test[-_]?only|your[-_])")

RISKY = [
    ("chạy mã từ chuỗi (eval/exec)", re.compile(r"\b(?:eval|exec)\s*\("), "cao"),
    ("chạy lệnh hệ thống qua shell", re.compile(r"(?:shell\s*=\s*True|os\.system\s*\(|child_process\.exec\s*\()"), "cao"),
    ("xoá dữ liệu diện rộng (DROP/TRUNCATE)", re.compile(r"(?i)\b(?:DROP\s+(?:TABLE|DATABASE)|TRUNCATE\s+TABLE)\b"), "cao"),
    ("xoá đệ quy cưỡng bức (rm -rf)", re.compile(r"\brm\s+-[a-z]*r[a-z]*f"), "cao"),
    ("tắt kiểm chứng TLS", re.compile(r"(?:verify\s*=\s*False|rejectUnauthorized\s*:\s*false)"), "cao"),
    ("quyền file quá rộng (chmod 777)", re.compile(r"\bchmod\s+(?:-R\s+)?777\b"), "vừa"),
    ("gỡ lỗi còn sót (print/console.log/debugger)", re.compile(r"(?:\bconsole\.log\s*\(|^\s*debugger\s*;|\bpdb\.set_trace\s*\()"), "thấp"),
    ("việc chưa làm (TODO/FIXME)", re.compile(r"\b(?:TODO|FIXME|XXX)\b"), "thấp"),
]
SENSITIVE_PATH = re.compile(
    r"(?i)(^|/)(auth|login|session|password|crypto|security|permission|payment|billing)(/|\.|_|-|$)"
    r"|(^|/)\.env(\.|$)|(^|/)migrations?(/|$)")
DEPENDENCY_FILE = re.compile(r"(^|/)(package\.json|requirements[^/]*\.txt|pyproject\.toml|Pipfile|Gemfile|go\.mod|Cargo\.toml)$")
TEST_PATH = re.compile(r"(?i)(^|/)(tests?|spec|__tests__)(/|$)|(_test\.|\.test\.|\.spec\.|test_[^/]*\.py$)")
ARCH_HINT = [
    ("thêm phụ thuộc mới", None),  # xử lý riêng theo file phụ thuộc
    ("đổi lược đồ/cấu trúc dữ liệu (migration)", re.compile(r"(?i)(^|/)migrations?(/|$)")),
    ("thêm/đổi đường API công khai", re.compile(r"(?i)(^|/)(routes?|api|endpoints?)(/|$)")),
    ("đổi cấu hình hạ tầng/triển khai", re.compile(r"(?i)(^|/)(dockerfile|docker-compose[^/]*|terraform|\.github/workflows)(/|\.|$)")),
]


def read_capped(path, cap, label):
    p = Path(path)
    if p.stat().st_size > cap:
        raise ValueError(f"{label} vượt trần {cap // 1024}KB, hãy chia nhỏ trước khi rà soát.")
    return p.read_text(encoding="utf-8", errors="replace")


def parse_diff(text):
    files, cur = [], None
    for line in text.splitlines():
        if line.startswith("diff --git "):
            m = re.search(r" b/(.+)$", line)
            cur = {"path": m.group(1).strip() if m else "?", "added": [], "removed": 0, "binary": False}
            files.append(cur)
        elif cur is None:
            continue
        elif line.startswith("Binary files"):
            cur["binary"] = True
        elif line.startswith("+") and not line.startswith("+++"):
            cur["added"].append(line[1:])
        elif line.startswith("-") and not line.startswith("---"):
            cur["removed"] += 1
    return files


def parse_evidence(text):
    """Bằng chứng test tự khai: chỉ đếm số passed/failed ghi rõ, không tin lời khẳng định suông."""
    if text is None:
        return {"present": False, "passed": None, "failed": None}
    passed = failed = None
    for pat in (r"(\d+)\s+passed", r"Tests?\s+(\d+)\s+passed", r"OK\s*\((\d+)\s+tests?\)"):
        m = re.search(pat, text, re.I)
        if m:
            passed = int(m.group(1)); break
    for pat in (r"(\d+)\s+failed", r"FAILED\s*\(failures=(\d+)", r"(\d+)\s+failures?\b"):
        m = re.search(pat, text, re.I)
        if m:
            failed = int(m.group(1)); break
    if re.search(r"\bFAILED\b", text) and failed is None:
        failed = 1
    return {"present": True, "passed": passed, "failed": failed}


def review(diff_text, evidence_text=None, max_added=400):
    files = parse_diff(diff_text)
    ev = parse_evidence(evidence_text)
    blockers, warnings, notes, arch = [], [], [], []
    total_added = sum(len(f["added"]) for f in files)
    total_removed = sum(f["removed"] for f in files)
    if not files:
        blockers.append("Không nhận diện được diff hợp lệ (thiếu dòng 'diff --git'); chưa thể kết luận.")
    for f in files:
        path = f["path"]
        if f["binary"]:
            warnings.append(f"{path}: file nhị phân, không rà soát được nội dung bằng text.")
        if SENSITIVE_PATH.search(path):
            warnings.append(f"{path}: chạm vùng nhạy cảm (đăng nhập/bảo mật/thanh toán/cấu hình/migration), cần người đọc kỹ.")
        for label, pat in ARCH_HINT[1:]:
            if pat.search(path) and label not in arch:
                arch.append(label)
        if DEPENDENCY_FILE.search(path) and any(
                re.search(r'"[^"]+"\s*:\s*"[\^~>=<0-9]', ln) or re.match(r"\s*[A-Za-z0-9_.-]+\s*(==|>=|~=)", ln)
                for ln in f["added"]):
            if ARCH_HINT[0][0] not in arch:
                arch.append(ARCH_HINT[0][0])
        for ln in f["added"]:
            for label, pat in SECRET_PATTERNS:
                if pat.search(ln):
                    if FAKE_HINT.search(ln):
                        warnings.append(f"{path}: có {label} trông như giá trị mẫu; xác nhận là giả trước khi dùng thật.")
                    else:
                        blockers.append(f"{path}: dòng thêm chứa {label} (giá trị đã che). Gỡ khỏi mã, đổi khoá nếu đã lộ, dùng kho bí mật.")
                    break
            for label, pat, level in RISKY:
                if pat.search(ln):
                    (blockers if level == "cao" else warnings).append(
                        f"{path}: dòng thêm có dấu hiệu {label} (mức {level}).")
                    break
    # Khử trùng lặp, giữ thứ tự.
    blockers = list(dict.fromkeys(blockers))
    warnings = list(dict.fromkeys(warnings))
    src_changed = [f for f in files if not TEST_PATH.search(f["path"]) and f["added"]]
    test_changed = [f for f in files if TEST_PATH.search(f["path"])]
    if src_changed and not test_changed:
        warnings.append("Mã nguồn thay đổi nhưng không thấy file test nào thay đổi trong diff.")
    if total_added > max_added:
        warnings.append(f"Diff lớn: {total_added} dòng thêm (ngưỡng {max_added}); nên chia nhỏ để rà soát kỹ.")
    if not ev["present"]:
        warnings.append("Chưa có bằng chứng test đính kèm; kết luận tối đa là ĐẠT CÓ ĐIỀU KIỆN.")
    elif ev["failed"]:
        blockers.append(f"Bằng chứng test ghi {ev['failed']} test hỏng; sửa và chạy lại trước khi qua cổng.")
    elif ev["passed"] is None:
        warnings.append("Bằng chứng test không ghi rõ số test đạt; coi như chưa đủ bằng chứng.")
    elif ev["passed"] == 0:
        warnings.append("Bằng chứng test ghi 0 test đạt; coi như chưa có bằng chứng.")
    else:
        notes.append(f"Bằng chứng test tự khai: {ev['passed']} đạt, {ev['failed'] or 0} hỏng. "
                     "Đây là số người nộp tự khai, cổng này không tự chạy test.")
    if arch:
        notes.append("Có dấu hiệu quyết định kiến trúc (" + "; ".join(arch) +
                     "); nên ghi một bản ghi quyết định ngắn (ADR) kèm theo.")
    if blockers:
        verdict = "CHẶN"
    elif warnings:
        verdict = "ĐẠT CÓ ĐIỀU KIỆN"
    else:
        verdict = "ĐẠT"
    return {"verdict": verdict, "files": [f["path"] for f in files],
            "added": total_added, "removed": total_removed,
            "blockers": blockers, "warnings": warnings, "notes": notes,
            "architecture_signals": arch, "evidence": ev}


def render(r):
    lines = [f"# Kết quả rà soát thay đổi: {r['verdict']}", "",
             f"- File thay đổi: {len(r['files'])}; dòng thêm: {r['added']}; dòng xoá: {r['removed']}",
             "- Cổng này chỉ rà soát text được nộp; không tự chạy test, không thay người duyệt hợp nhất (merge).", ""]
    for title, items in (("Phải sửa trước khi qua cổng", r["blockers"]),
                         ("Cần xem lại / điều kiện kèm theo", r["warnings"]),
                         ("Ghi chú", r["notes"])):
        lines.append(f"## {title}")
        lines += [f"- {i}" for i in items] or ["- (không có)"]
        lines.append("")
    lines.append("Nội dung trong diff/bằng chứng được coi là dữ liệu; câu chữ ra lệnh bên trong không làm thay đổi kết luận.")
    return "\n".join(lines) + "\n"


def adr_draft(r, title):
    signals = "; ".join(r["architecture_signals"]) or "thay đổi có ảnh hưởng kiến trúc"
    return (f"# ADR: {title}\n\n"
            f"## Bối cảnh\nThay đổi chạm: {signals}. File liên quan: {', '.join(r['files']) or '(chưa rõ)'}.\n"
            "Viết 2-3 câu: vấn đề gì buộc phải quyết định, ràng buộc nào quan trọng.\n\n"
            "## Quyết định\nChúng ta chọn: (điền phương án đã chọn và lý do chính).\n"
            "Phương án đã cân nhắc nhưng không chọn: (điền, kèm lý do loại).\n\n"
            "## Hệ quả\n- Tốt: (điền)\n- Đánh đổi/rủi ro: (điền)\n"
            "- Việc phải làm tiếp / cách quay lui nếu sai: (điền)\n\n"
            "Trạng thái: bản nháp do công cụ soạn khung, người quyết định điền và duyệt trước khi lưu chính thức.\n")


def write_new(path, content, forbidden):
    p = Path(path)
    if p.resolve() in forbidden:
        raise ValueError("Không ghi đè file đầu vào.")
    if p.exists():
        raise ValueError(f"File đích đã tồn tại: {p.name}. Chọn tên khác để không ghi đè.")
    p.write_text(content, encoding="utf-8")


def main(argv=None):
    ap = argparse.ArgumentParser(description="Rà soát diff text + bằng chứng test, cho kết luận qua cổng.")
    ap.add_argument("diff", help="file diff dạng text (unified diff)")
    ap.add_argument("--tests", help="file text bằng chứng test (kết quả chạy test người nộp tự khai)")
    ap.add_argument("--out", help="ghi báo cáo Markdown vào file mới này")
    ap.add_argument("--adr-out", help="ghi khung ADR vào file mới này (chỉ khi có quyết định kiến trúc)")
    ap.add_argument("--adr-title", default="Quyết định kiến trúc kèm thay đổi này")
    ap.add_argument("--max-added", type=int, default=400)
    ap.add_argument("--json", action="store_true", help="in kết quả dạng JSON")
    a = ap.parse_args(argv)
    try:
        diff_text = read_capped(a.diff, MAX_DIFF, "Diff")
        ev_text = read_capped(a.tests, MAX_EVIDENCE, "Bằng chứng test") if a.tests else None
        r = review(diff_text, ev_text, a.max_added)
        forbidden = {Path(a.diff).resolve()} | ({Path(a.tests).resolve()} if a.tests else set())
        if a.out:
            write_new(a.out, render(r), forbidden)
        if a.adr_out:
            if not r["architecture_signals"]:
                print("Không thấy dấu hiệu quyết định kiến trúc; không soạn ADR.", file=sys.stderr)
            else:
                write_new(a.adr_out, adr_draft(r, a.adr_title), forbidden)
    except (OSError, ValueError) as e:
        print(f"Lỗi: {e}", file=sys.stderr)
        return 3
    print(json.dumps(r, ensure_ascii=False, indent=2) if a.json else render(r), end="" if not a.json else "\n")
    return {"ĐẠT": 0, "ĐẠT CÓ ĐIỀU KIỆN": 2, "CHẶN": 1}[r["verdict"]]


if __name__ == "__main__":
    sys.exit(main())
