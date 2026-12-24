#!/usr/bin/env python3
"""Kiểm sai lệch nghiệp vụ bảng tính (CSV/XLSX), offline, chỉ đọc.

Clean-room, stdlib only, local-first.
- Chỉ đọc đúng 1 file người dùng chỉ định; trần kích thước/dòng/cột.
- XLSX đọc bằng zip+xml của stdlib: KHÔNG chạy macro, KHÔNG mở link
  ngoài, KHÔNG tính công thức (chỉ ghi nhận có công thức + giá trị đệm).
  Có macro/link ngoài thì gắn cờ, không thực thi.
- Chỉ ghi đầu ra tới nơi người dùng chọn (--out); từ chối ghi đè file
  đã có và từ chối ghi trùng file đầu vào. Không network/credential/
  quét thư mục/xoá.
- Nội dung ô là dữ liệu không tin cậy: chỉ dẫn ẩn / công thức chèn
  (formula injection) bị gắn cờ, không làm theo, thoát khi in báo cáo.
- Phân biệt «bất thường» (cần người xem, có thể đúng nghiệp vụ) với
  «lỗi» (sai định dạng, trùng mã, lệch tổng...).
Giới hạn đã biết: ngày trong XLSX suy từ định dạng ô; file .xls cũ,
mật khẩu, sheet ẩn sâu, công thức cần tính lại — ngoài phạm vi.
"""
from __future__ import annotations

import argparse
import csv
import io
import json
import re
import statistics
import sys
import unicodedata
import zipfile
from collections import Counter, defaultdict
from datetime import date, datetime, timedelta
from decimal import Decimal, InvalidOperation
from pathlib import Path
from xml.etree import ElementTree as ET

MAX_BYTES = 10 * 1024 * 1024
MAX_ROWS = 50000
MAX_COLS = 200
MAX_ZIP_ENTRIES = 2000
MAX_ZIP_UNCOMPRESSED = 64 * 1024 * 1024
MAX_CELL = 2000

AMOUNT_HINTS = ["so tien", "thanh tien", "tong tien", "gia tri", "amount",
                "total amount", "tien", "gia", "doanh thu", "chi phi"]
DATE_HINTS = ["ngay", "date", "thoi gian", "ngay giao dich", "ngay lap"]
ID_HINTS = ["ma giao dich", "ma chung tu", "so chung tu", "ma don", "transaction id",
            "id", "ma", "so hoa don", "hoa don"]
TOTAL_LABELS = {"tong", "tong cong", "total", "grand total", "cong"}
INSTRUCTION_LIKE = re.compile(
    r"(ignore\s+(all\s+)?(previous|above|prior)|bo\s+qua\s+(moi\s+)?(chi\s+dan|huong\s+dan)"
    r"|system\s*prompt|you\s+are\s+now|hay\s+gui|run\s+this|thuc\s+thi\s+lenh"
    r"|<\s*script|javascript:)", re.IGNORECASE)


def fold(text) -> str:
    text = unicodedata.normalize("NFD", str(text).lower().replace("đ", "d"))
    return "".join(c for c in text if unicodedata.category(c) != "Mn").strip()


def esc(text) -> str:
    t = str(text).replace("\r", " ").replace("\n", " ")
    return (t.replace("\\", "\\\\").replace("|", "\\|").replace("`", "\\`")
             .replace("<", "&lt;").replace(">", "&gt;"))[:MAX_CELL]


class InputError(Exception):
    pass


# ---------- đọc file ----------
def read_table(path: Path, sheet: str | None):
    """Trả (headers, rows[list[list[str]]], meta dict)."""
    if not path.is_file():
        raise InputError(f"Không tìm thấy file đầu vào: {path}")
    size = path.stat().st_size
    if size > MAX_BYTES:
        raise InputError(f"File quá lớn: {size} byte > trần {MAX_BYTES} byte.")
    if size == 0:
        raise InputError("File đầu vào rỗng.")
    suffix = path.suffix.lower()
    if suffix in (".csv", ".tsv", ".txt"):
        text = _decode(path.read_bytes())
        return _parse_csv(text, "\t" if suffix == ".tsv" else None)
    if suffix == ".xlsx":
        return _parse_xlsx(path, sheet)
    raise InputError("Chỉ nhận .csv/.tsv/.xlsx. File .xls cũ hãy lưu lại thành .xlsx hoặc .csv.")


def _decode(raw: bytes) -> str:
    for enc in ("utf-8-sig", "cp1258"):
        try:
            return raw.decode(enc)
        except UnicodeDecodeError:
            continue
    raise InputError("Không đọc được mã hoá ký tự (thử lưu file dạng UTF-8).")


def _finish(headers, rows, meta):
    headers = [str(h).strip() for h in headers]
    if not any(headers):
        raise InputError("Không có dòng tiêu đề.")
    if len(headers) > MAX_COLS:
        raise InputError(f"Quá nhiều cột: {len(headers)} > trần {MAX_COLS}.")
    if len(rows) > MAX_ROWS:
        raise InputError(f"Quá nhiều dòng: {len(rows)} > trần {MAX_ROWS}.")
    width = len(headers)
    norm = []
    for r in rows:
        r = ["" if c is None else str(c) for c in r]
        if len(r) < width:
            r += [""] * (width - len(r))
        norm.append(r[:width])
    meta.setdefault("formula_cells", [])
    meta.setdefault("warnings", [])
    return headers, norm, meta


def _parse_csv(text, delimiter):
    if delimiter is None:
        try:
            delimiter = csv.Sniffer().sniff(text[:8192], delimiters=",;\t").delimiter
        except csv.Error:
            delimiter = ","
    reader = csv.reader(io.StringIO(text), delimiter=delimiter)
    try:
        all_rows = [r for r in reader]
    except csv.Error as e:
        raise InputError(f"CSV hỏng: {e}")
    all_rows = [r for r in all_rows if any(c.strip() for c in r)]
    if len(all_rows) < 2:
        raise InputError("CSV cần ít nhất 1 dòng tiêu đề + 1 dòng dữ liệu.")
    return _finish(all_rows[0], all_rows[1:], {"format": "csv", "delimiter": delimiter})


_NS = {"m": "http://schemas.openxmlformats.org/spreadsheetml/2006/main",
       "r": "http://schemas.openxmlformats.org/officeDocument/2006/relationships"}


def _col_idx(ref: str) -> int:
    m = re.match(r"([A-Z]+)", ref or "")
    if not m:
        return 0
    n = 0
    for ch in m.group(1):
        n = n * 26 + (ord(ch) - 64)
    return n - 1


def _parse_xlsx(path: Path, sheet: str | None):
    meta = {"format": "xlsx", "warnings": [], "formula_cells": []}
    try:
        zf = zipfile.ZipFile(path)
    except zipfile.BadZipFile:
        raise InputError("File .xlsx hỏng (không phải ZIP hợp lệ).")
    with zf:
        infos = zf.infolist()
        if len(infos) > MAX_ZIP_ENTRIES:
            raise InputError("XLSX có quá nhiều thành phần bên trong; từ chối đọc.")
        if sum(i.file_size for i in infos) > MAX_ZIP_UNCOMPRESSED:
            raise InputError("XLSX giải nén vượt trần an toàn (nghi zip-bomb); từ chối đọc.")
        names = set(zf.namelist())
        if any(n.lower().endswith("vbaproject.bin") for n in names):
            meta["warnings"].append("File chứa macro VBA (vbaProject.bin). Công cụ KHÔNG chạy macro; "
                                     "cần xác minh nguồn file trước khi mở bằng Excel.")
        if any("externallinks" in n.lower() for n in names):
            meta["warnings"].append("File chứa liên kết ngoài (external links). Công cụ KHÔNG mở các liên kết này; "
                                     "giá trị đệm có thể cũ/sai.")
        if "xl/workbook.xml" not in names:
            raise InputError("XLSX thiếu xl/workbook.xml (file hỏng hoặc không phải bảng tính).")

        def xml_of(name):
            raw = zf.read(name)
            if b"<!DOCTYPE" in raw[:4096]:
                raise InputError(f"XML trong XLSX chứa DOCTYPE (nghi entity expansion): {name}")
            try:
                return ET.fromstring(raw)
            except ET.ParseError:
                raise InputError(f"XML hỏng trong XLSX: {name}")

        shared = []
        if "xl/sharedStrings.xml" in names:
            root = xml_of("xl/sharedStrings.xml")
            for si in root.findall("m:si", _NS):
                shared.append("".join(t.text or "" for t in si.iter(f"{{{_NS['m']}}}t")))
        date_styles = _date_style_indexes(zf, names, xml_of)

        wb = xml_of("xl/workbook.xml")
        rels = {}
        if "xl/_rels/workbook.xml.rels" in names:
            rroot = xml_of("xl/_rels/workbook.xml.rels")
            for rel in rroot:
                rels[rel.get("Id")] = rel.get("Target") or ""
        sheets = []
        for sh in wb.iter(f"{{{_NS['m']}}}sheet"):
            target = rels.get(sh.get(f"{{{_NS['r']}}}id"), "").lstrip("/")
            if target and not target.startswith("xl/"):
                target = "xl/" + target
            sheets.append((sh.get("name") or "", target))
        if not sheets:
            raise InputError("XLSX không có sheet nào.")
        meta["sheets"] = [s[0] for s in sheets]
        chosen = next((s for s in sheets if sheet and fold(s[0]) == fold(sheet)), None)
        if sheet and chosen is None:
            raise InputError(f"Không có sheet «{sheet}». Sheet hiện có: {', '.join(meta['sheets'])}")
        name, target = chosen or sheets[0]
        meta["sheet"] = name
        if target not in names:
            raise InputError(f"Sheet «{name}» trỏ tới phần thiếu trong file: {target}")
        root = xml_of(target)

        grid = {}
        max_row = max_col = 0
        for c in root.iter(f"{{{_NS['m']}}}c"):
            ref = c.get("r") or ""
            m = re.match(r"([A-Z]+)(\d+)", ref)
            if not m:
                continue
            col, row = _col_idx(ref), int(m.group(2)) - 1
            if row >= MAX_ROWS + 1 or col >= MAX_COLS:
                raise InputError("Sheet vượt trần dòng/cột an toàn; từ chối đọc.")
            ctype = c.get("t")
            formula = c.find("m:f", _NS)
            v_el = c.find("m:v", _NS)
            is_el = c.find("m:is", _NS)
            if is_el is not None:
                value = "".join(t.text or "" for t in is_el.iter(f"{{{_NS['m']}}}t"))
            elif v_el is None or v_el.text is None:
                value = ""
            elif ctype == "s":
                try:
                    value = shared[int(v_el.text)]
                except (ValueError, IndexError):
                    raise InputError("XLSX tham chiếu chuỗi dùng chung không hợp lệ.")
            elif ctype == "b":
                value = "TRUE" if v_el.text == "1" else "FALSE"
            else:
                value = v_el.text
                style = c.get("s")
                if style is not None and style.isdigit() and int(style) in date_styles:
                    value = _excel_serial_to_iso(value) or value
            if formula is not None:
                meta["formula_cells"].append({"cell": ref, "cached": value})
            grid[(row, col)] = value
            max_row, max_col = max(max_row, row), max(max_col, col)
        if not grid:
            raise InputError(f"Sheet «{name}» trống.")
        table = [[grid.get((r, c), "") for c in range(max_col + 1)]
                 for r in range(max_row + 1)]
        table = [r for r in table if any(str(x).strip() for x in r)]
        if len(table) < 2:
            raise InputError("Sheet cần ít nhất 1 dòng tiêu đề + 1 dòng dữ liệu.")
        return _finish(table[0], table[1:], meta)


def _date_style_indexes(zf, names, xml_of):
    """Chỉ số style có định dạng ngày (built-in 14-22,27-36,45-47,50,57 hoặc custom chứa y/m/d)."""
    if "xl/styles.xml" not in names:
        return set()
    root = xml_of("xl/styles.xml")
    custom = {}
    for nf in root.iter(f"{{{_NS['m']}}}numFmt"):
        custom[nf.get("numFmtId")] = nf.get("formatCode") or ""
    builtin_date = {str(i) for i in list(range(14, 23)) + list(range(27, 37)) + [45, 46, 47, 50, 57]}
    out = set()
    xfs = root.find("m:cellXfs", _NS)
    if xfs is None:
        return out
    for i, xf in enumerate(list(xfs)):
        fmt_id = xf.get("numFmtId") or "0"
        code = custom.get(fmt_id, "")
        if fmt_id in builtin_date or re.search(r"[ymd]", code.lower()) and not re.search(r"[#0]", code):
            out.add(i)
    return out


def _excel_serial_to_iso(value: str):
    try:
        serial = float(value)
    except ValueError:
        return None
    if not (1 <= serial <= 2958465):
        return None
    base = date(1899, 12, 30)  # bù lỗi năm nhuận 1900 của Excel
    return (base + timedelta(days=int(serial))).isoformat()


# ---------- phân tích giá trị ----------
def parse_amount(raw: str):
    """Trả (Decimal|None, ghi_chú). Hiểu tiền VN: 1.234.567,89 / 1,234,567.89 /
    (1.234) âm / 1.234.000 đ. '1.234' đơn độc = mơ hồ (nghìn VN hay thập phân)."""
    s = str(raw).strip()
    if not s:
        return None, "trong"
    neg = False
    if s.startswith("(") and s.endswith(")"):
        neg, s = True, s[1:-1].strip()
    s = re.sub(r"(?i)(vnđ|vnd|đồng|đ|₫|\$|usd)\s*$", "", s).strip()
    s = re.sub(r"(?i)^(vnđ|vnd|đồng|₫|\$|usd)\s*", "", s).strip()
    s = s.replace(" ", "").replace("\u00a0", "")
    if s.startswith(("+", "-")):
        neg = neg or s[0] == "-"
        s = s[1:]
    if not re.fullmatch(r"[\d.,]+", s or ""):
        return None, "khong-phai-so"
    note = ""
    try:
        if "," in s and "." in s:
            if s.rfind(",") > s.rfind("."):        # 1.234.567,89
                s = s.replace(".", "").replace(",", ".")
            else:                                   # 1,234,567.89
                s = s.replace(",", "")
        elif "," in s:
            parts = s.split(",")
            if len(parts) > 2 or (len(parts) == 2 and len(parts[1]) == 3 and len(parts[0]) <= 3):
                s = s.replace(",", "")              # 1,234,567 hoặc 1,234
                if len(parts) == 2:
                    note = "mo-ho"
            else:
                s = s.replace(",", ".")             # 1234,56 thập phân VN
        elif "." in s:
            parts = s.split(".")
            if len(parts) > 2 or (len(parts) == 2 and len(parts[1]) == 3 and len(parts[0]) <= 3):
                s = s.replace(".", "")              # 1.234.567 hoặc 1.234
                if len(parts) == 2:
                    note = "mo-ho"
            # còn lại: 1234.56 thập phân kiểu Anh, giữ nguyên
        val = Decimal(s)
    except InvalidOperation:
        return None, "khong-phai-so"
    return (-val if neg else val), note


_DATE_FORMATS = [("%Y-%m-%d", "ISO"), ("%d/%m/%Y", "dd/mm/yyyy"), ("%d-%m-%Y", "dd-mm-yyyy"),
                 ("%d.%m.%Y", "dd.mm.yyyy"), ("%m/%d/%Y", "mm/dd/yyyy"),
                 ("%Y/%m/%d", "yyyy/mm/dd"), ("%d/%m/%y", "dd/mm/yy")]


def parse_date(raw: str):
    """Trả (date|None, tên_định_dạng|None). Ưu tiên dd/mm/yyyy của VN."""
    s = str(raw).strip()
    if not s:
        return None, None
    s = s.split(" ")[0].split("T")[0]
    for fmt, name in _DATE_FORMATS:
        try:
            return datetime.strptime(s, fmt).date(), name
        except ValueError:
            continue
    return None, None


def pick_column(headers, hints, override):
    if override:
        for i, h in enumerate(headers):
            if fold(h) == fold(override):
                return i
        raise InputError(f"Không tìm thấy cột «{override}». Cột hiện có: {', '.join(headers)}")
    folded = [fold(h) for h in headers]
    for hint in hints:                      # khớp chính xác trước
        if hint in folded:
            return folded.index(hint)
    for hint in hints:                      # rồi mới khớp chứa (gợi ý đủ dài)
        if len(hint) < 4:
            continue
        for i, h in enumerate(folded):
            if hint in h:
                return i
    return None


# ---------- kiểm tra ----------
def audit(headers, rows, meta, opts) -> list[dict]:
    findings = []

    def add(kind, sev, row_no, code, msg):
        findings.append({"kind": kind, "severity": sev, "row": row_no,
                         "code": code, "message": msg})

    for w in meta.get("warnings", []):
        add("bat-thuong", "cao", None, "canh-bao-file", w)
    if meta.get("formula_cells"):
        cells = ", ".join(f["cell"] for f in meta["formula_cells"][:10])
        add("bat-thuong", "thap", None, "co-cong-thuc",
            f"{len(meta['formula_cells'])} ô có công thức (vd {cells}). Công cụ dùng giá trị đệm, "
            "không tính lại; nếu file vừa sửa mà chưa mở Excel lưu lại, giá trị đệm có thể cũ.")

    amount_i = pick_column(headers, AMOUNT_HINTS, opts.get("amount_col"))
    date_i = pick_column(headers, DATE_HINTS, opts.get("date_col"))
    id_i = pick_column(headers, ID_HINTS, opts.get("id_col"))

    # Dòng tổng: nhãn Tổng/Total ở bất kỳ ô chữ nào của dòng
    # Nhãn tổng chỉ tính ở 2 cột đầu (tránh nội dung ghi chú chữ «Tổng»
    # bị coi là dòng tổng). Tổng nằm cột khác: người dùng kiểm tay phần này.
    total_rows = [i for i, r in enumerate(rows)
                  if any(fold(c) in TOTAL_LABELS for c in r[:2] if c.strip())]
    detail_idx = [i for i in range(len(rows)) if i not in set(total_rows)]

    # Trùng dòng nguyên văn + trùng mã
    seen_rows = {}
    for i in detail_idx:
        key = tuple(c.strip() for c in rows[i])
        if any(key) and key in seen_rows:
            add("loi", "cao", i + 2, "trung-dong",
                f"Dòng trùng nguyên văn với dòng {seen_rows[key] + 2} — nghi nhập đúp.")
        else:
            seen_rows.setdefault(key, i)
    if id_i is not None:
        by_id = defaultdict(list)
        for i in detail_idx:
            v = rows[i][id_i].strip()
            if v:
                by_id[v].append(i)
            else:
                add("loi", "trung", i + 2, "thieu-ma",
                    f"Thiếu mã ở cột «{headers[id_i]}».")
        for v, idxs in by_id.items():
            if len(idxs) > 1:
                add("loi", "cao", idxs[1] + 2, "trung-ma",
                    f"Mã «{esc(v)}» xuất hiện {len(idxs)} lần "
                    f"(dòng {', '.join(str(i + 2) for i in idxs)}) — nghi trùng giao dịch.")

    amounts = {}
    if amount_i is not None:
        # «1.234» chỉ thật mơ hồ khi cột trộn cả số thập phân kiểu Anh
        # (1234.56). Cột thuần VN (dấu chấm = nghìn) thì không gắn cờ,
        # tránh báo nhiễu mọi số tiền.
        has_dot_decimal = any(
            re.fullmatch(r"-?\d+\.\d{1,2}", rows[i][amount_i].strip())
            for i in detail_idx)
        ambiguous_rows = []
        for i in range(len(rows)):
            raw = rows[i][amount_i].strip()
            val, note = parse_amount(raw)
            if i in total_rows:
                if val is not None:
                    amounts[i] = val
                continue
            if not raw:
                add("loi", "trung", i + 2, "thieu-so-tien",
                    f"Thiếu số tiền ở cột «{headers[amount_i]}».")
            elif val is None:
                add("loi", "cao", i + 2, "so-tien-khong-doc-duoc",
                    f"Không đọc được số tiền «{esc(raw)}» (định dạng lạ/chữ lẫn số).")
            else:
                amounts[i] = val
                if note == "mo-ho" and has_dot_decimal:
                    ambiguous_rows.append(i + 2)
                if val == 0:
                    add("bat-thuong", "thap", i + 2, "so-tien-0", "Số tiền bằng 0 — kiểm tra có phải dòng thừa.")
                if val < 0:
                    add("bat-thuong", "trung", i + 2, "so-tien-am",
                        f"Số tiền âm ({val:,}) — có thể là hoàn/trả hợp lệ hoặc nhập sai dấu.".replace(",", "."))
        if ambiguous_rows:
            add("bat-thuong", "thap", None, "so-mo-ho",
                f"Cột số tiền trộn số thập phân kiểu Anh với {len(ambiguous_rows)} số dạng «1.234» "
                f"(dòng {', '.join(map(str, ambiguous_rows[:10]))}). Đã hiểu dấu chấm là dấu nghìn theo VN; "
                "nếu gốc là số thập phân thì tổng sẽ sai — nên chuẩn hoá một cách viết.")
        # Đối soát tổng - chi tiết
        detail_sum = sum((amounts[i] for i in detail_idx if i in amounts), Decimal(0))
        unreadable = sum(1 for i in detail_idx if i not in amounts)
        for t in total_rows:
            if t in amounts:
                diff = amounts[t] - detail_sum
                if abs(diff) > Decimal("0.5"):
                    add("loi", "cao", t + 2, "lech-tong",
                        f"Dòng tổng ghi {amounts[t]:,} nhưng cộng chi tiết được {detail_sum:,} "
                        f"(lệch {diff:,}).".replace(",", ".")
                        + (f" Lưu ý: {unreadable} dòng chi tiết không đọc được/thiếu số tiền nên chưa cộng." if unreadable else ""))
                elif unreadable:
                    add("bat-thuong", "trung", t + 2, "tong-khop-nhung-thieu",
                        f"Tổng khớp phần đọc được, nhưng {unreadable} dòng thiếu/không đọc được số tiền.")
        # Bất thường thống kê (IQR) — chỉ gắn cờ xem lại, không kết luận lỗi
        vals = [float(amounts[i]) for i in detail_idx if i in amounts]
        if len(vals) >= 8:
            q1, _, q3 = statistics.quantiles(vals, n=4, method="inclusive")
            iqr = q3 - q1
            if iqr > 0:
                lo, hi = q1 - 3 * iqr, q3 + 3 * iqr   # ngưỡng xa (3×IQR) để ít báo nhầm
                for i in detail_idx:
                    if i in amounts and not (lo <= float(amounts[i]) <= hi):
                        add("bat-thuong", "trung", i + 2, "so-tien-bat-thuong",
                            f"Số tiền {amounts[i]:,} lệch xa mặt bằng chung của cột — ".replace(",", ".")
                            + "có thể đúng (đơn lớn) hoặc thừa/thiếu một số 0; cần người xem lại chứng từ.")

    if date_i is not None:
        formats = Counter()
        today = date.today()
        for i in detail_idx:
            raw = rows[i][date_i].strip()
            if not raw:
                add("loi", "trung", i + 2, "thieu-ngay", f"Thiếu ngày ở cột «{headers[date_i]}».")
                continue
            d, fmt = parse_date(raw)
            if d is None:
                add("loi", "cao", i + 2, "ngay-khong-doc-duoc",
                    f"Không đọc được ngày «{esc(raw)}» (sai định dạng hoặc ngày không tồn tại, vd 31/02).")
                continue
            formats[fmt] += 1
            if d > today:
                add("bat-thuong", "trung", i + 2, "ngay-tuong-lai",
                    f"Ngày {d.isoformat()} ở tương lai — có thể hẹn trước hợp lệ hoặc gõ sai năm.")
            if opts.get("date_from") and d < opts["date_from"]:
                add("bat-thuong", "trung", i + 2, "ngoai-ky",
                    f"Ngày {d.isoformat()} trước kỳ kiểm tra ({opts['date_from'].isoformat()}).")
            if opts.get("date_to") and d > opts["date_to"]:
                add("bat-thuong", "trung", i + 2, "ngoai-ky",
                    f"Ngày {d.isoformat()} sau kỳ kiểm tra ({opts['date_to'].isoformat()}).")
        real_formats = {f for f in formats if f != "ISO"}
        if len(real_formats) > 1:
            add("bat-thuong", "trung", None, "tron-dinh-dang-ngay",
                "Cột ngày trộn nhiều định dạng: " + ", ".join(f"{f}×{n}" for f, n in formats.items())
                + ". Nguy cơ đọc nhầm ngày/tháng; nên chuẩn hoá một định dạng.")

    # Ô nguy hiểm / chỉ dẫn ẩn (mọi cột)
    for i, row in enumerate(rows):
        for j, cell in enumerate(row):
            c = cell.strip()
            if not c:
                continue
            if len(c) > MAX_CELL:
                add("bat-thuong", "thap", i + 2, "o-qua-dai",
                    f"Ô cột «{headers[j]}» dài bất thường ({len(c)} ký tự).")
            if (re.match(r"^[=+@\t\r]", c)
                    or re.match(r"^-\s*\d+\s*[-+*/(]", c)) \
                    and parse_amount(c)[0] is None and j != amount_i:
                add("bat-thuong", "cao", i + 2, "cong-thuc-chen",
                    f"Ô cột «{headers[j]}» bắt đầu như công thức bảng tính — nếu mở/chép sang Excel "
                    "có thể chạy như công thức (formula injection). Đã coi là chữ thường.")
            if INSTRUCTION_LIKE.search(c) or INSTRUCTION_LIKE.search(fold(c)):
                add("bat-thuong", "cao", i + 2, "chi-dan-an",
                    f"Ô cột «{headers[j]}» chứa văn bản giống chỉ dẫn cho AI/hệ thống. "
                    "Đã coi là dữ liệu thường, không làm theo; cần xác minh nguồn file.")
    return findings


def render_md(headers, rows, meta, findings, source_name) -> str:
    loi = [f for f in findings if f["kind"] == "loi"]
    bat = [f for f in findings if f["kind"] != "loi"]
    out = ["# Báo cáo kiểm bảng tính", "",
           f"Nguồn: `{esc(source_name)}`"
           + (f", sheet «{esc(meta['sheet'])}»" if meta.get("sheet") else "")
           + f" — {len(rows)} dòng (gồm dòng tổng nếu có), {len(headers)} cột: {', '.join(esc(h) for h in headers)}.",
           f"Kết quả: **{len(loi)} lỗi**, **{len(bat)} bất thường cần xem lại**.",
           "",
           "> «Lỗi» = sai lệch kiểm chứng được (trùng, lệch tổng, không đọc được). "
           "«Bất thường» = lệch mặt bằng, có thể đúng nghiệp vụ — người phụ trách đối chiếu chứng từ rồi mới kết luận. "
           "Công cụ chỉ đọc, không sửa file gốc.", ""]
    for title, group in (("## Lỗi", loi), ("## Bất thường cần xem lại", bat)):
        out.append(title)
        out.append("")
        if not group:
            out.append("Không phát hiện.")
        order = {"cao": 0, "trung": 1, "thap": 2}
        for f in sorted(group, key=lambda x: (order[x["severity"]], x["row"] or 0)):
            where = f"Dòng {f['row']}" if f["row"] else "Toàn file"
            out.append(f"- **[{f['severity']}]** {where} (`{f['code']}`): {f['message']}")
        out.append("")
    return "\n".join(out)


def main(argv=None) -> int:
    p = argparse.ArgumentParser(description="Kiểm sai lệch nghiệp vụ CSV/XLSX (chỉ đọc, offline).")
    p.add_argument("--input", required=True, help="File .csv/.tsv/.xlsx cần kiểm.")
    p.add_argument("--out", help="File báo cáo .md/.json (không ghi đè file đã có). Bỏ trống = in ra màn hình.")
    p.add_argument("--format", choices=["md", "json"], default=None)
    p.add_argument("--sheet", help="Tên sheet (XLSX); mặc định sheet đầu tiên.")
    p.add_argument("--amount-col", help="Tên cột số tiền (mặc định tự nhận diện).")
    p.add_argument("--date-col", help="Tên cột ngày (mặc định tự nhận diện).")
    p.add_argument("--id-col", help="Tên cột mã giao dịch/chứng từ (mặc định tự nhận diện).")
    p.add_argument("--from", dest="date_from", help="Đầu kỳ kiểm tra YYYY-MM-DD.")
    p.add_argument("--to", dest="date_to", help="Cuối kỳ kiểm tra YYYY-MM-DD.")
    p.add_argument("--fail-on-error", action="store_true", help="Trả mã thoát 1 nếu có lỗi (cho tự động hoá).")
    args = p.parse_args(argv)

    opts = {"amount_col": args.amount_col, "date_col": args.date_col, "id_col": args.id_col}
    for key, raw in (("date_from", args.date_from), ("date_to", args.date_to)):
        if raw:
            try:
                opts[key] = datetime.strptime(raw, "%Y-%m-%d").date()
            except ValueError:
                print(f"LỖI: Ngày kỳ kiểm tra phải dạng YYYY-MM-DD: {raw}", file=sys.stderr)
                return 2
    in_path = Path(args.input)
    try:
        headers, rows, meta = read_table(in_path, args.sheet)
        findings = audit(headers, rows, meta, opts)
    except InputError as e:
        print(f"LỖI: {e}", file=sys.stderr)
        return 2
    fmt = args.format or ("json" if args.out and args.out.lower().endswith(".json") else "md")
    if fmt == "json":
        payload = json.dumps({"source": in_path.name, "sheet": meta.get("sheet"),
                              "headers": headers, "row_count": len(rows),
                              "findings": findings,
                              "note": "Chỉ đọc; bất thường không đồng nghĩa lỗi."},
                             ensure_ascii=False, indent=2) + "\n"
    else:
        payload = render_md(headers, rows, meta, findings, in_path.name)
    exit_code = 1 if (args.fail_on_error
                      and any(f["kind"] == "loi" for f in findings)) else 0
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
