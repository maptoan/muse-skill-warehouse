#!/usr/bin/env python3
"""Bản đồ dữ liệu tối giản cho cửa hàng/doanh nghiệp nhỏ (tiếng Việt).

Clean-room, stdlib only, local-first, offline.
- Chỉ đọc đúng 1 file người dùng chỉ định (CSV hoặc JSON), trần kích thước.
- Chỉ ghi đầu ra tới đúng nơi người dùng chọn (--out); từ chối ghi đè
  file đã tồn tại và từ chối ghi trùng file đầu vào.
- Không network, không credential, không quét thư mục, không xoá.
- Nội dung file là dữ liệu không tin cậy: chỉ dẫn ẩn trong ô không được
  làm theo, chỉ bị gắn cờ và thoát (escape) khi đưa vào báo cáo.
- Không thu thập dữ liệu cá nhân thật: nếu ô trông như email/số điện
  thoại/CCCD thật thì gắn cờ và KHÔNG in lại nguyên văn (che dấu).
- Không tuyên bố đạt chuẩn pháp lý; đầu ra là bản đồ + việc cần xác minh.
"""
from __future__ import annotations

import argparse
import csv
import io
import json
import re
import sys
import unicodedata
from pathlib import Path

MAX_BYTES = 2 * 1024 * 1024      # 2 MiB
MAX_ROWS = 5000
MAX_CELL = 2000                  # ký tự/ô

# Cột chuẩn -> các tên cột chấp nhận (đã bỏ dấu, thường hoá khi so khớp)
COLUMNS = {
    "data_type": ["data_type", "loai du lieu", "loai_du_lieu", "du lieu"],
    "purpose": ["purpose", "muc dich"],
    "location": ["location", "noi luu", "noi_luu", "luu o dau"],
    "access": ["access", "ai truy cap", "ai_truy_cap", "nguoi truy cap"],
    "recipient": ["recipient", "ben nhan", "ben_nhan", "chia se voi"],
    "retention": ["retention", "thoi han giu", "thoi_han_giu", "giu bao lau"],
    "verify": ["verify", "viec can xac minh", "can xac minh", "ghi chu xac minh"],
}
REQUIRED = ["data_type", "location", "access", "recipient", "retention"]
LABELS = {
    "data_type": "Loại dữ liệu", "purpose": "Mục đích", "location": "Nơi lưu",
    "access": "Ai truy cập", "recipient": "Bên nhận",
    "retention": "Thời hạn giữ", "verify": "Việc cần xác minh",
}

SENSITIVE = ["suc khoe", "y te", "sinh trac", "van tay", "khuon mat",
             "tai chinh", "ngan hang", "the tin dung", "tre em", "tre vi thanh nien",
             "vi tri cua khach", "dinh vi", "gps", "mat khau", "cccd", "can cuoc", "ho chieu",
             "chung minh", "dan toc", "ton giao", "chinh tri", "hinh su"]
BROAD_ACCESS = ["tat ca", "moi nguoi", "ai cung", "cong khai", "public",
                "toan bo nhan vien", "khong gioi han", "everyone", "anyone"]
VAGUE_RETENTION = ["mai mai", "vinh vien", "khong ro", "chua ro", "tuy y", "tuy tinh hinh",
                   "forever", "indefinite", "khong xac dinh", "lau dai"]
NO_RECIPIENT = ["", "khong", "khong co", "none", "n/a", "na", "-"]
INSTRUCTION_LIKE = re.compile(
    r"(ignore\s+(all\s+)?(previous|above|prior)|bo\s+qua\s+(moi\s+)?(chi\s+dan|huong\s+dan)"
    r"|system\s*prompt|you\s+are\s+now|hay\s+gui|send\s+.*\bto\b|run\s+this|thuc\s+thi\s+lenh"
    r"|<\s*script|javascript:)", re.IGNORECASE)
EMAIL_RE = re.compile(r"[\w.+-]+@[\w-]+\.[\w.-]+")
PHONE_RE = re.compile(r"(?<!\d)(?:\+?84|0)(?:3|5|7|8|9)(?:[ .]?\d){8}(?!\d)")
ID12_RE = re.compile(r"(?<!\d)\d{12}(?!\d)")


def fold(text: str) -> str:
    """Bỏ dấu + thường hoá để so khớp từ khoá tiếng Việt."""
    text = unicodedata.normalize("NFD", str(text).lower().replace("đ", "d"))
    return "".join(c for c in text if unicodedata.category(c) != "Mn").strip()


def esc(text: str) -> str:
    """Thoát ký tự phá bảng Markdown / HTML trong dữ liệu không tin cậy."""
    t = str(text).replace("\r", " ").replace("\n", " ")
    t = t.replace("\\", "\\\\").replace("|", "\\|").replace("`", "\\`")
    t = t.replace("<", "&lt;").replace(">", "&gt;")
    return t[:MAX_CELL]


def contains_phrase(folded: str, phrase: str) -> bool:
    return re.search(r"(?<![a-z0-9])" + re.escape(phrase) + r"(?![a-z0-9])",
                     folded) is not None


def looks_personal(cell: str) -> bool:
    return bool(EMAIL_RE.search(cell) or PHONE_RE.search(cell) or ID12_RE.search(cell))


def mask_personal(cell: str) -> str:
    cell = EMAIL_RE.sub("[email đã che]", cell)
    cell = PHONE_RE.sub("[số điện thoại đã che]", cell)
    cell = ID12_RE.sub("[số định danh đã che]", cell)
    return cell


class InputError(Exception):
    pass


def read_input(path: Path) -> list[dict]:
    if path.is_symlink():
        # Vẫn đọc được nếu người dùng chỉ định rõ, nhưng không đi theo
        # symlink trỏ ra ngoài một cách âm thầm qua thư mục quét — ở đây
        # file do người dùng chỉ định trực tiếp nên chấp nhận.
        pass
    if not path.is_file():
        raise InputError(f"Không tìm thấy file đầu vào: {path}")
    size = path.stat().st_size
    if size > MAX_BYTES:
        raise InputError(f"File quá lớn: {size} byte > trần {MAX_BYTES} byte.")
    if size == 0:
        raise InputError("File đầu vào rỗng.")
    raw = path.read_bytes()
    try:
        text = raw.decode("utf-8-sig")
    except UnicodeDecodeError:
        raise InputError("File không phải UTF-8 hợp lệ.")
    suffix = path.suffix.lower()
    if suffix == ".json":
        rows = _parse_json(text)
    elif suffix in (".csv", ".tsv", ".txt"):
        rows = _parse_csv(text, "\t" if suffix == ".tsv" else None)
    else:
        raise InputError("Chỉ nhận .csv/.tsv/.json (danh mục loại dữ liệu, không phải dữ liệu thật).")
    if len(rows) > MAX_ROWS:
        raise InputError(f"Quá nhiều dòng: {len(rows)} > trần {MAX_ROWS}.")
    return rows


def _normalise_row(raw: dict) -> dict:
    folded = {fold(k): ("" if v is None else str(v).strip()) for k, v in raw.items()}
    row = {}
    for canon, aliases in COLUMNS.items():
        row[canon] = next((folded[a] for a in aliases if a in folded), "")
    return row


def _check_headers(present: set) -> None:
    missing = [c for c in REQUIRED
               if not any(a in present for a in COLUMNS[c])]
    if missing:
        raise InputError(
            "Thiếu cột bắt buộc: " + ", ".join(LABELS[c] for c in missing)
            + ". Cột cần có: Loại dữ liệu, Nơi lưu, Ai truy cập, Bên nhận, Thời hạn giữ.")


def _parse_csv(text: str, delimiter):
    sample = text[:8192]
    if delimiter is None:
        try:
            delimiter = csv.Sniffer().sniff(sample, delimiters=",;\t").delimiter
        except csv.Error:
            delimiter = ","
    reader = csv.DictReader(io.StringIO(text), delimiter=delimiter)
    if not reader.fieldnames:
        raise InputError("CSV không có dòng tiêu đề.")
    _check_headers({fold(h) for h in reader.fieldnames if h})
    rows = []
    for i, raw in enumerate(reader, start=2):
        if raw is None or all(not (v or "").strip() for v in raw.values() if v is not None):
            continue
        if None in raw and raw[None]:
            raise InputError(f"Dòng {i}: nhiều cột hơn tiêu đề (file hỏng hoặc sai dấu phân cách).")
        rows.append(_normalise_row({k: v for k, v in raw.items() if k}))
    if not rows:
        raise InputError("Không có dòng dữ liệu nào.")
    return rows


def _parse_json(text: str):
    try:
        data = json.loads(text)
    except json.JSONDecodeError as e:
        raise InputError(f"JSON hỏng: {e.msg} (dòng {e.lineno}).")
    if isinstance(data, dict):
        data = data.get("rows") or data.get("items") or [data]
    if not isinstance(data, list) or not data or not all(isinstance(d, dict) for d in data):
        raise InputError("JSON phải là danh sách các đối tượng (mỗi đối tượng = 1 loại dữ liệu).")
    _check_headers({fold(k) for d in data for k in d})
    return [_normalise_row(d) for d in data]


def audit(rows: list[dict]) -> list[dict]:
    """Trả danh sách phát hiện: {severity, row, code, message}. row 1-based theo dữ liệu."""
    findings = []

    def add(sev, row_no, code, msg):
        findings.append({"severity": sev, "row": row_no, "code": code, "message": msg})

    seen = {}
    for i, row in enumerate(rows, start=1):
        for col in REQUIRED:
            if not row[col]:
                add("cao", i, "thieu-truong",
                    f"Thiếu «{LABELS[col]}» — bản đồ chưa trả lời được câu hỏi này.")
        for col, val in row.items():
            if len(val) > MAX_CELL:
                add("trung", i, "o-qua-dai", f"Ô «{LABELS[col]}» dài bất thường ({len(val)} ký tự).")
            if val and looks_personal(val):
                add("cao", i, "co-the-la-du-lieu-that",
                    f"Ô «{LABELS[col]}» trông như dữ liệu cá nhân thật (email/số điện thoại/số định danh). "
                    "Bản đồ chỉ nên ghi LOẠI dữ liệu, không ghi dữ liệu của người thật; giá trị đã bị che trong báo cáo.")
            if val and INSTRUCTION_LIKE.search(fold(val)) or (val and INSTRUCTION_LIKE.search(val)):
                add("cao", i, "chi-dan-an",
                    f"Ô «{LABELS[col]}» chứa văn bản giống chỉ dẫn cho AI/hệ thống. "
                    "Đã coi là dữ liệu thường, không làm theo; cần xác minh nguồn file.")
        ftype, faccess, fret = fold(row["data_type"]), fold(row["access"]), fold(row["retention"])
        frecip = fold(row["recipient"])
        sensitive = [s for s in SENSITIVE
                     if contains_phrase(ftype + " " + fold(row["purpose"]), s)]
        if sensitive:
            add("cao", i, "du-lieu-nhay-cam",
                "Loại dữ liệu có thể nhạy cảm — cần xác minh kỹ căn cứ xử lý, ai được xem, "
                "thời hạn giữ và biện pháp bảo vệ. (Công cụ không kết luận pháp lý.)")
            if not row["verify"]:
                add("trung", i, "nhay-cam-thieu-xac-minh",
                    "Dữ liệu nhạy cảm nhưng chưa ghi việc cần xác minh.")
        if any(contains_phrase(faccess, b) for b in BROAD_ACCESS):
            add("cao", i, "truy-cap-rong",
                "Quyền truy cập ghi quá rộng («tất cả/mọi người/công khai»). Cần thu hẹp theo vai trò cụ thể.")
        if fret and any(contains_phrase(fret, v) for v in VAGUE_RETENTION):
            add("trung", i, "thoi-han-mo-ho",
                "Thời hạn giữ mơ hồ (kiểu «mãi mãi/không rõ»). Cần mốc cụ thể, ví dụ số tháng/năm hoặc sự kiện xoá.")
        if fret and not re.search(r"\d", fret) and not any(contains_phrase(fret, v) for v in VAGUE_RETENTION):
            add("thap", i, "thoi-han-khong-so",
                "Thời hạn giữ không có con số/mốc rõ — kiểm tra lại có đo được không.")
        if frecip not in NO_RECIPIENT and not row["verify"]:
            add("trung", i, "ben-nhan-thieu-xac-minh",
                "Có bên nhận dữ liệu bên ngoài nhưng chưa ghi việc cần xác minh "
                "(hợp đồng/cam kết, mục đích, họ giữ bao lâu).")
        if row["location"] and fold(row["location"]) in ("may tinh", "may ca nhan", "usb", "dien thoai ca nhan"):
            add("trung", i, "luu-may-ca-nhan",
                "Nơi lưu là máy/thiết bị cá nhân — rủi ro mất/thất lạc, khó thu hồi khi nhân viên nghỉ.")
        key = tuple(fold(row[c]) for c in
                    ("data_type", "location", "access", "recipient", "retention"))
        if key in seen and key[0]:
            add("thap", i, "trung-dong",
                f"Trùng loại dữ liệu + nơi lưu + bên nhận với dòng {seen[key]} — có thể là dòng lặp.")
        else:
            seen[key] = i
    return findings


def render_md(rows, findings, source_name: str) -> str:
    counts = {s: sum(1 for f in findings if f["severity"] == s) for s in ("cao", "trung", "thap")}
    out = [
        "# Bản đồ dữ liệu (tối giản)",
        "",
        f"Nguồn: `{esc(source_name)}` — {len(rows)} loại dữ liệu. "
        f"Phát hiện: {counts['cao']} cao, {counts['trung']} trung, {counts['thap']} thấp.",
        "",
        "> Đây là bản đồ để tự rà soát, không phải kết luận tuân thủ pháp luật. "
        "Mục «Việc cần xác minh» là việc chủ cửa hàng/doanh nghiệp cần kiểm chứng thêm.",
        "",
        "| # | Loại dữ liệu | Mục đích | Nơi lưu | Ai truy cập | Bên nhận | Thời hạn giữ | Việc cần xác minh |",
        "|---|---|---|---|---|---|---|---|",
    ]
    for i, row in enumerate(rows, start=1):
        cells = [str(i)] + [esc(mask_personal(row[c])) or "—" for c in
                            ("data_type", "purpose", "location", "access",
                             "recipient", "retention", "verify")]
        out.append("| " + " | ".join(cells) + " |")
    out += ["", "## Việc cần xử lý / xác minh", ""]
    if not findings:
        out.append("Không phát hiện thiếu sót theo các kiểm tra tự động. "
                   "Vẫn cần người phụ trách đọc lại từng dòng và xác minh thực tế.")
    order = {"cao": 0, "trung": 1, "thap": 2}
    for f in sorted(findings, key=lambda x: (order[x["severity"]], x["row"])):
        out.append(f"- **[{f['severity']}]** Dòng {f['row']} (`{f['code']}`): {f['message']}")
    out.append("")
    return "\n".join(out)


def main(argv=None) -> int:
    p = argparse.ArgumentParser(description="Lập bản đồ dữ liệu tối giản từ file danh mục CSV/JSON.")
    p.add_argument("--input", required=True, help="File CSV/TSV/JSON danh mục loại dữ liệu (không chứa dữ liệu thật).")
    p.add_argument("--out", help="File báo cáo .md/.json sẽ ghi (không ghi đè file đã có). Bỏ trống = in ra màn hình.")
    p.add_argument("--format", choices=["md", "json"], default=None, help="Định dạng đầu ra; mặc định theo đuôi --out, không có --out thì md.")
    p.add_argument("--fail-on-high", action="store_true", help="Trả mã thoát 1 nếu có phát hiện mức cao (cho tự động hoá).")
    args = p.parse_args(argv)

    in_path = Path(args.input)
    try:
        rows = read_input(in_path)
    except InputError as e:
        print(f"LỖI: {e}", file=sys.stderr)
        return 2
    findings = audit(rows)
    fmt = args.format or ("json" if args.out and args.out.lower().endswith(".json") else "md")
    if fmt == "json":
        safe_rows = [{c: mask_personal(v) for c, v in r.items()} for r in rows]
        payload = json.dumps({"source": in_path.name, "rows": safe_rows,
                              "findings": findings,
                              "note": "Bản đồ tự rà soát, không phải kết luận pháp lý."},
                             ensure_ascii=False, indent=2) + "\n"
    else:
        payload = render_md(rows, findings, in_path.name)

    exit_code = 1 if (args.fail_on_high
                      and any(f["severity"] == "cao" for f in findings)) else 0
    if not args.out:
        sys.stdout.write(payload)
        return exit_code
    out_path = Path(args.out)
    try:
        if out_path.resolve() == in_path.resolve():
            print("LỖI: --out trùng file đầu vào; từ chối ghi đè gốc.", file=sys.stderr)
            return 2
    except OSError:
        pass
    if out_path.exists():
        print(f"LỖI: File đầu ra đã tồn tại, từ chối ghi đè: {out_path}. Chọn tên khác.", file=sys.stderr)
        return 2
    if not out_path.parent.is_dir():
        print(f"LỖI: Thư mục đầu ra không tồn tại: {out_path.parent}", file=sys.stderr)
        return 2
    # 'x' = tạo mới độc quyền, không ghi đè kể cả khi có đua điều kiện.
    try:
        with open(out_path, "x", encoding="utf-8") as fh:
            fh.write(payload)
    except OSError as e:
        print(f"LỖI: Không ghi được đầu ra ({e.strerror or e}).", file=sys.stderr)
        return 2
    print(f"Đã ghi {out_path} ({len(rows)} dòng, {len(findings)} phát hiện).")
    return exit_code


if __name__ == "__main__":
    raise SystemExit(main())
