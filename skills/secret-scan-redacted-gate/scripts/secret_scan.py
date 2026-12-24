#!/usr/bin/env python3
"""Quét secret trong file/diff CHỈ ĐỊNH. Output: vị trí + loại + đuôi che
(**** + tối đa 2 ký tự cuối). Không bao giờ in giá trị. Stdlib, offline."""
import argparse, json, math, os, re, sys

MAX_BYTES = 2_000_000
PLACEHOLDER = re.compile(r"(?i)^(x+|\*+|\.+|example|sample|demo|changeme|change-me|"
                         r"placeholder|your[-_].*|<[^>]*>|\$\{[^}]*\}|\{\{[^}]*\}\}|"
                         r"null|none|true|false|test|dummy|redacted|che|masked)$")

def _privkey_pat():
    # Dựng động, tránh chuỗi tiêu đề khoá riêng nguyên văn trong mã nguồn.
    return r"-{5}" + "BEGIN " + r"(?:RSA |EC |DSA |OPENSSH |PGP )?" + "PRIV" + "ATE KEY" + r"-{5}"

PATTERNS = [
    ("private-key-header", re.compile(_privkey_pat())),
    ("aws-access-key", re.compile(r"\b(?:AKIA|ASIA)[0-9A-Z]{16}\b")),
    ("google-api-key", re.compile(r"\bAIza[0-9A-Za-z\-_]{35}\b")),
    ("github-token", re.compile(r"\b(?:ghp|gho|ghu|ghs|ghr)_[0-9A-Za-z]{36,}\b"
                                r"|\bgithub_pat_[0-9A-Za-z_]{40,}\b")),
    ("gitlab-token", re.compile(r"\bglpat-[0-9A-Za-z\-_]{20,}\b")),
    ("slack-token", re.compile(r"\bxox[baprs]-[0-9A-Za-z-]{10,}\b")),
    ("stripe-key", re.compile(r"\b[rs]k_(?:live|test)_[0-9A-Za-z]{16,}\b")),
    ("openai-style-key", re.compile(r"\bsk-(?:proj-)?[0-9A-Za-z\-_]{20,}\b")),
    ("jwt", re.compile(r"\beyJ[0-9A-Za-z\-_]{8,}\.eyJ[0-9A-Za-z\-_]{8,}\.[0-9A-Za-z\-_]{8,}\b")),
    ("bearer-token", re.compile(r"(?i)\bBearer\s+([0-9A-Za-z\-_\.]{16,})")),
    ("url-credential", re.compile(r"\b[a-z][a-z0-9+.-]*://[^/\s:@]+:([^/\s@]{4,})@")),
    ("generic-assignment", re.compile(
        r"(?i)\b(api[_-]?key|apikey|secret|token|password|passwd|pwd|access[_-]?key|"
        r"private[_-]?key|client[_-]?secret|auth[_-]?token)\b\s*[:=]\s*"
        r"['\"]?([^\s'\"#,;]{8,})")),
]


def tail(value):
    v = value.strip()
    return "****" + v[-2:] if len(v) >= 6 else "****"


def _is_placeholder(v):
    v = v.strip().strip("'\"")
    return bool(PLACEHOLDER.match(v)) or v.startswith(("os.environ", "process.env",
                                                       "getenv", "env(", "config."))


def _entropy(s):
    if not s:
        return 0.0
    freq = {c: s.count(c) / len(s) for c in set(s)}
    return -sum(p * math.log2(p) for p in freq.values())


def scan_text(text, path="<text>"):
    findings, seen = [], set()
    for lineno, line in enumerate(text.splitlines(), 1):
        for kind, rx in PATTERNS:
            for m in rx.finditer(line):
                value = m.group(m.lastindex) if m.lastindex else m.group(0)
                if kind == "generic-assignment":
                    if _is_placeholder(value):
                        continue
                    # Giá trị ngắn/entropy thấp kiểu 'password123' vẫn bắt nếu có số+chữ;
                    # bỏ qua từ thường toàn chữ thường dài (mô tả, không phải secret).
                    if (m.group(1).lower() not in ("password", "passwd", "pwd")
                            and value.isalpha() and value.islower() and _entropy(value) < 3.2):
                        continue
                if kind in ("bearer-token", "url-credential") and _is_placeholder(value):
                    continue
                key = (lineno, kind, m.start())
                if key in seen:
                    continue
                seen.add(key)
                findings.append({"path": path, "line": lineno, "column": m.start() + 1,
                                 "kind": kind, "tail_redacted": tail(value),
                                 "length": len(value)})
    # Gộp trùng vị trí: pattern cụ thể thắng generic cùng dòng/cột gần nhau.
    findings.sort(key=lambda f: (f["line"], f["column"], f["kind"] == "generic-assignment"))
    out, used = [], set()
    for f in findings:
        k = (f["line"], f["tail_redacted"], f["length"])
        if k in used and f["kind"] == "generic-assignment":
            continue
        used.add(k); out.append(f)
    return out


def scan_diff(text):
    """Chỉ quét dòng THÊM (+) trong unified diff; vị trí theo file đích."""
    findings, cur, new_line = [], "<diff>", 0
    for raw in text.splitlines():
        if raw.startswith("+++ "):
            cur = raw[4:].strip()
            if cur.startswith("b/"):
                cur = cur[2:]
        elif raw.startswith("@@"):
            m = re.search(r"\+(\d+)", raw)
            new_line = int(m.group(1)) if m else 0
        elif raw.startswith("+") and not raw.startswith("+++"):
            for f in scan_text(raw[1:], cur):
                f["line"] = new_line
                findings.append(f)
            new_line += 1
        elif raw.startswith("-") and not raw.startswith("---"):
            pass
        elif not raw.startswith("\\"):
            new_line += 1
    return findings


def scan_file(path):
    if os.path.islink(path):
        return [], f"{path}: symlink, bỏ qua (không đi theo liên kết)"
    size = os.path.getsize(path)
    if size > MAX_BYTES:
        return [], f"{path}: {size} byte > trần {MAX_BYTES}, bỏ qua"
    with open(path, "rb") as fh:
        data = fh.read()
    if b"\x00" in data[:8192]:
        return [], f"{path}: nhị phân, bỏ qua"
    return scan_text(data.decode("utf-8", "replace"), path), None


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("paths", nargs="*")
    ap.add_argument("--diff", help="file unified diff, chỉ quét dòng thêm")
    a = ap.parse_args(argv)
    findings, notes = [], []
    if a.diff:
        with open(a.diff, encoding="utf-8", errors="replace") as f:
            findings += scan_diff(f.read())
    for p in a.paths:
        if os.path.isdir(p):
            notes.append(f"{p}: thư mục — chỉ quét file chỉ định tường minh, không đệ quy")
            continue
        try:
            f, note = scan_file(p)
        except OSError as e:
            notes.append(f"{p}: lỗi đọc {e}"); continue
        findings += f
        if note:
            notes.append(note)
    print(json.dumps({"findings": findings, "count": len(findings), "notes": notes,
                      "gate": "FAIL" if findings else "PASS"},
                     ensure_ascii=False, indent=2))
    return 1 if findings else 0


if __name__ == "__main__":
    sys.exit(main())
