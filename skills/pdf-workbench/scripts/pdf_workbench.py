#!/usr/bin/env python3
"""Kiểm tra cấu trúc PDF từ dữ liệu đã trích xuất (JSON hoặc text).

Chỉ dùng thư viện chuẩn. Không mở file PDF nhị phân, không chạy JavaScript,
không mở tệp đính kèm, không ký/gửi/nộp, không mạng, không cài đặt gì.
Đầu vào là bản trích xuất do người dùng tự tạo/chỉ định; đầu ra là báo cáo
Markdown kèm checklist nhìn trực quan từng trang mẫu.
"""
import argparse
import json
import re
import sys
from pathlib import Path

MAX_INPUT_BYTES = 1_000_000
MAX_PAGES = 500
MIN_PAGE_TEXT_CHARS = 20
SECRET_HINTS = ("password", "mat_khau", "mật khẩu", "token", "secret", "api_key", "private_key")


def esc(text):
    """Chống chèn Markdown/HTML từ dữ liệu trích xuất."""
    s = str(text if text is not None else "")
    s = s.replace("\\", "\\\\")
    for ch in "`*{}[]()#|<>":
        s = s.replace(ch, "\\" + ch)
    return s.replace("\n", " ").replace("\r", " ")[:200]


def is_secret_like(key, value):
    k = str(key).lower()
    return any(h in k for h in SECRET_HINTS) and bool(str(value).strip())


def parse_text_input(raw):
    """Text trích xuất: trang ngăn bằng form-feed hoặc dòng '--- PAGE n ---'."""
    parts = re.split(r"(?m)^---\s*PAGE\s+\d+\s*---\s*$|\f", raw)
    pages = [{"page": i + 1, "text": p.strip()} for i, p in enumerate(parts) if p.strip() or i == 0]
    return {"document": {}, "pages": pages, "form_fields": []}


def load_input(path):
    data = Path(path).read_bytes()
    if len(data) > MAX_INPUT_BYTES:
        raise ValueError(f"Đầu vào quá lớn (>{MAX_INPUT_BYTES} byte). Hãy trích xuất rút gọn rồi kiểm lại.")
    if data[:5] == b"%PDF-":
        raise ValueError("Đây là file PDF nhị phân. Script chỉ nhận JSON/text đã trích xuất, không mở PDF trực tiếp.")
    text = data.decode("utf-8", errors="strict")
    stripped = text.lstrip()
    if stripped.startswith("{"):
        obj = json.loads(text)
        if not isinstance(obj, dict):
            raise ValueError("JSON phải là một object có document/pages/form_fields.")
        return obj
    return parse_text_input(text)


def check(data):
    """Trả (findings, stats). finding = (mức, mã, mô tả). Mức: BLOCK/WARN/INFO."""
    findings = []

    def add(level, code, msg):
        findings.append((level, code, msg))

    doc = data.get("document") or {}
    pages = data.get("pages") or []
    fields = data.get("form_fields") or []
    if not isinstance(doc, dict) or not isinstance(pages, list) or not isinstance(fields, list):
        raise ValueError("document phải là object; pages và form_fields phải là danh sách.")

    # Bí mật lỡ đưa vào bản trích xuất: cảnh báo, không chép giá trị.
    def scan_secret(obj, where):
        if isinstance(obj, dict):
            for k, v in obj.items():
                if is_secret_like(k, v):
                    add("BLOCK", "SECRET_FIELD", f"Trường giống bí mật ở {where}: '{esc(k)}'. Xoá khỏi bản trích xuất, không chia sẻ báo cáo này kèm giá trị đó.")
                scan_secret(v, where)
        elif isinstance(obj, list):
            for item in obj:
                scan_secret(item, where)
    scan_secret(data, "bản trích xuất")

    # Metadata
    if not str(doc.get("title") or "").strip():
        add("WARN", "NO_TITLE", "Thiếu tiêu đề tài liệu (title) trong metadata.")
    if not str(doc.get("language") or "").strip():
        add("WARN", "NO_LANGUAGE", "Thiếu ngôn ngữ tài liệu (language); trình đọc màn hình có thể đọc sai.")
    if doc.get("encrypted"):
        add("WARN", "ENCRYPTED", "Tài liệu có mã hoá/mật khẩu mở. Kiểm tra người nhận có mở được không; không ghi mật khẩu vào báo cáo.")
    if doc.get("has_javascript"):
        add("BLOCK", "HAS_JAVASCRIPT", "Tài liệu chứa JavaScript. Dừng: không mở/chạy; hỏi nguồn gửi bản sạch không script.")
    if doc.get("has_attachments"):
        add("BLOCK", "HAS_ATTACHMENTS", "Tài liệu chứa tệp đính kèm. Dừng: không mở tệp đính kèm; hỏi nguồn gửi riêng qua kênh đã kiểm chứng.")
    if doc.get("is_signed"):
        add("INFO", "SIGNED_CLAIM", "Bản trích xuất ghi tài liệu có chữ ký. Script này không kiểm chứng chữ ký; cần công cụ kiểm ký riêng nếu việc đó quan trọng.")

    # Trang
    if not pages:
        add("BLOCK", "NO_PAGES", "Không có trang nào trong bản trích xuất.")
    if len(pages) > MAX_PAGES:
        add("BLOCK", "TOO_MANY_PAGES", f"Quá nhiều trang ({len(pages)} > {MAX_PAGES}). Chia nhỏ để kiểm.")
    declared = doc.get("page_count")
    if isinstance(declared, int) and declared != len(pages):
        add("WARN", "PAGE_COUNT_MISMATCH", f"Metadata ghi {declared} trang nhưng bản trích xuất có {len(pages)} trang.")
    seen = set()
    prev_heading = 0
    total_tables = 0
    for idx, page in enumerate(pages, start=1):
        if not isinstance(page, dict):
            add("BLOCK", "BAD_PAGE", f"Mục trang thứ {idx} không phải object.")
            continue
        num = page.get("page", idx)
        if not isinstance(num, int) or num < 1:
            add("BLOCK", "BAD_PAGE_NUMBER", f"Số trang không hợp lệ ở mục thứ {idx}: {esc(num)}.")
            num = idx
        if num in seen:
            add("BLOCK", "DUPLICATE_PAGE", f"Trang {num} xuất hiện hơn một lần trong bản trích xuất.")
        seen.add(num)
        if num != idx:
            add("WARN", "PAGE_ORDER", f"Trang ở vị trí {idx} mang số {num}; thứ tự có thể bị đảo hoặc thiếu trang.")
        text = str(page.get("text") or "")
        if len(text.strip()) < MIN_PAGE_TEXT_CHARS:
            add("WARN", "EMPTY_OR_SCANNED_PAGE", f"Trang {num}: text trích xuất rất ngắn ({len(text.strip())} ký tự). Có thể là trang quét ảnh, trang trống, hoặc trích xuất lỗi — phải nhìn trực quan.")
        if page.get("overflow"):
            add("WARN", "LAYOUT_OVERFLOW", f"Trang {num}: có dấu hiệu chữ tràn lề/cắt nội dung.")
        if page.get("rotated"):
            add("WARN", "PAGE_ROTATED", f"Trang {num}: trang bị xoay; kiểm tra hướng đọc khi render.")
        alt_missing = page.get("images_without_alt") or 0
        if isinstance(alt_missing, int) and alt_missing > 0:
            add("WARN", "IMAGE_NO_ALT", f"Trang {num}: {alt_missing} hình chưa có mô tả thay thế (alt text).")
        tables = page.get("tables") or 0
        if isinstance(tables, int) and tables > 0:
            total_tables += tables
            if page.get("table_header_missing"):
                add("WARN", "TABLE_NO_HEADER", f"Trang {num}: bảng có thể thiếu dòng tiêu đề cột.")
        for level in page.get("headings") or []:
            if isinstance(level, int):
                if prev_heading and level > prev_heading + 1:
                    add("WARN", "HEADING_SKIP", f"Trang {num}: cấp tiêu đề nhảy từ {prev_heading} xuống {level}, cấu trúc đọc có thể rối.")
                prev_heading = level
    if pages and seen and seen != set(range(1, max(seen) + 1)):
        missing = sorted(set(range(1, max(seen) + 1)) - seen)
        add("WARN", "MISSING_PAGES", f"Thiếu số trang trong bản trích xuất: {missing[:20]}.")

    # Form
    names = set()
    for i, field in enumerate(fields, start=1):
        if not isinstance(field, dict):
            add("BLOCK", "BAD_FIELD", f"Trường form thứ {i} không phải object.")
            continue
        name = str(field.get("name") or "").strip()
        if not name:
            add("WARN", "FIELD_NO_NAME", f"Trường form thứ {i} không có tên; khó đối chiếu khi điền/kiểm.")
        elif name in names:
            add("WARN", "FIELD_DUPLICATE", f"Tên trường form bị trùng: '{esc(name)}'.")
        names.add(name)
        if field.get("required") and not field.get("value_present"):
            add("WARN", "FIELD_REQUIRED_EMPTY", f"Trường bắt buộc '{esc(name or i)}' chưa có giá trị trong bản trích xuất.")
        fpage = field.get("page")
        if isinstance(fpage, int) and pages and not (1 <= fpage <= len(pages)):
            add("WARN", "FIELD_PAGE_OUT_OF_RANGE", f"Trường '{esc(name or i)}' ghi ở trang {fpage}, ngoài khoảng 1–{len(pages)}.")

    stats = {"pages": len(pages), "tables": total_tables, "form_fields": len(fields),
             "title": str(doc.get("title") or "").strip()}
    return findings, stats


def verdict(findings):
    if any(level == "BLOCK" for level, _, _ in findings):
        return "DỪNG — có điểm chặn"
    if any(level == "WARN" for level, _, _ in findings):
        return "CẦN SỬA / KIỂM THÊM"
    return "KHÔNG THẤY LỖI CẤU TRÚC (vẫn phải nhìn trực quan)"


def render(data, findings, stats):
    pages = data.get("pages") or []
    sample = sorted({1, len(pages), (len(pages) + 1) // 2} - {0}) if pages else []
    lines = [
        "# Báo cáo kiểm tra PDF (từ bản trích xuất)",
        "",
        "> Script chỉ kiểm metadata/cấu trúc của bản trích xuất JSON/text. Nó không mở PDF,",
        "> không chạy JavaScript, không mở tệp đính kèm, không kiểm chứng chữ ký,",
        "> không ký/gửi/nộp tài liệu. Kết quả sạch không thay việc nhìn trực quan.",
        "",
        f"**Kết luận: {verdict(findings)}**",
        "",
        f"- Tiêu đề: {esc(stats['title']) or '(thiếu)'}",
        f"- Số trang trong bản trích xuất: {stats['pages']}",
        f"- Số bảng ghi nhận: {stats['tables']}",
        f"- Số trường form: {stats['form_fields']}",
        "",
        "## Phát hiện",
        "",
    ]
    if findings:
        for level, code, msg in findings:
            lines.append(f"- [{level}] `{code}` — {msg}")
    else:
        lines.append("- Không có phát hiện cấu trúc nào.")
    lines += [
        "",
        "## Checklist nhìn trực quan (làm tay trên bản render)",
        "",
        f"- [ ] Mở render, nhìn kỹ trang mẫu: {', '.join(map(str, sample)) or '(không có trang)'} (đầu/giữa/cuối).",
        "- [ ] Mỗi trang mẫu: chữ không tràn lề, không bị cắt, không chồng lên nhau; số trang khớp.",
        "- [ ] Bảng: cột thẳng, dòng tiêu đề rõ, số không bị xuống dòng lạ, tổng cộng khớp mắt thường.",
        "- [ ] Form (nếu có): bấm/thử từng trường bắt buộc, thứ tự Tab hợp lý, nhãn trường rõ.",
        "- [ ] Hình/đồ thị: rõ nét, không vỡ, chú thích khớp nội dung quanh đó.",
        "- [ ] Liên kết/mục lục (nếu có): bấm thử vài chỗ, tới đúng trang/đích.",
        "- [ ] In thử hoặc xem ở 100%: cỡ chữ đọc được, lề đủ, không mất nội dung ở mép.",
        "- [ ] So bản render với bản trích xuất: đoạn nào trích xuất thiếu/sai thứ tự thì ghi lại trang đó.",
        "",
        "## Việc tiếp theo",
        "",
        "Sửa các điểm BLOCK/WARN ở trên (hoặc ghi rõ lý do chấp nhận), trích xuất lại, chạy kiểm lại.",
        "Chỉ ký/gửi/nộp bằng quy trình riêng đã được phê duyệt — skill này không làm việc đó.",
        "",
    ]
    return "\n".join(lines)


def main(argv=None):
    ap = argparse.ArgumentParser(description="Kiểm tra cấu trúc PDF từ JSON/text đã trích xuất.")
    ap.add_argument("input", help="File JSON hoặc text đã trích xuất (không phải PDF nhị phân)")
    ap.add_argument("--out", required=True, help="File báo cáo Markdown sẽ ghi")
    ap.add_argument("--force", action="store_true", help="Cho phép ghi đè báo cáo cũ")
    ap.add_argument("--fail-on-block", action="store_true", help="Trả mã 1 nếu có điểm BLOCK")
    args = ap.parse_args(argv)
    inp, out = Path(args.input), Path(args.out)
    try:
        if inp.resolve() == out.resolve():
            print("Lỗi: file báo cáo không được trùng file đầu vào.", file=sys.stderr)
            return 2
        if out.exists() and not args.force:
            print("Lỗi: file báo cáo đã tồn tại. Chọn tên khác hoặc thêm --force.", file=sys.stderr)
            return 2
        data = load_input(inp)
        findings, stats = check(data)
        out.write_text(render(data, findings, stats), encoding="utf-8")
    except (OSError, ValueError, UnicodeDecodeError) as exc:
        print(f"Lỗi: {exc}", file=sys.stderr)
        return 2
    print(verdict(findings))
    if args.fail_on_block and any(level == "BLOCK" for level, _, _ in findings):
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
