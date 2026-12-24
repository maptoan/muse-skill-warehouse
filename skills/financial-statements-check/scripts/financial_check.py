#!/usr/bin/env python3
"""Đối chiếu số liệu báo cáo tài chính từ CSV do người dùng tự nhập/trích.

Chỉ dùng thư viện chuẩn, tính bằng Decimal. Không kết luận kiểm toán,
không khuyến nghị đầu tư/mua bán, không mạng, không đọc file ngoài CSV
được chỉ định. Mỗi số phải truy được về trang/bảng nguồn.
"""
import argparse
import csv
import io
import re
import sys
from decimal import Decimal, InvalidOperation
from pathlib import Path

MAX_INPUT_BYTES = 1_000_000
MAX_ROWS = 5000
DEFAULT_VARIANCE_PCT = Decimal("10")
IDENTITY_TOLERANCE_PCT = Decimal("0.5")
REQUIRED_COLUMNS = {"code", "item", "period", "value", "unit", "source_page", "source_table"}
KNOWN_CODES = {
    "revenue", "cogs", "gross_profit", "net_income", "total_assets",
    "total_liabilities", "equity", "current_assets", "current_liabilities",
    "cash", "operating_cash_flow",
}


def esc(text):
    s = str(text if text is not None else "")
    s = s.replace("\\", "\\\\")
    for ch in "`*{}[]()#|<>":
        s = s.replace(ch, "\\" + ch)
    return s.replace("\n", " ").replace("\r", " ")[:200]


def parse_number(raw):
    """Nhận 1234.56 / 1,234.56 / 1.234,56 / (1.234) âm / 12% . Trả Decimal hoặc None."""
    s = str(raw or "").strip().replace("\u00a0", "").replace(" ", "")
    if not s:
        return None
    negative = False
    if s.startswith("(") and s.endswith(")"):
        negative, s = True, s[1:-1]
    if s.endswith("%"):
        s = s[:-1]
    if s.startswith(("+", "-")):
        negative = negative or s[0] == "-"
        s = s[1:]
    if not re.fullmatch(r"[0-9][0-9.,]*", s):
        return None
    if "," in s and "." in s:
        # Dấu thập phân là dấu xuất hiện cuối cùng.
        if s.rfind(",") > s.rfind("."):
            s = s.replace(".", "").replace(",", ".")
        else:
            s = s.replace(",", "")
    elif "," in s:
        parts = s.split(",")
        # 1,234 (nhóm nghìn) khác 12,5 (thập phân): nhóm cuối đúng 3 số và
        # phần đầu <=3 số, lặp đều -> nghìn; còn lại -> thập phân.
        if all(len(p) == 3 for p in parts[1:]) and 1 <= len(parts[0]) <= 3:
            # Mơ hồ 1,234: coi là nghìn (phổ biến trong CSV xuất máy); ghi rõ trong README.
            s = s.replace(",", "")
        else:
            s = s.replace(",", ".")
    elif s.count(".") > 1:
        s = s.replace(".", "")
    elif s.count(".") == 1:
        head, tail = s.split(".")
        # 1.234 mơ hồ: trong số tiền kiểu Việt Nam thường là nghìn.
        # 0.500 giữ là thập phân. Ghi rõ quy ước này trong README.
        if len(tail) == 3 and 1 <= len(head) <= 3 and head != "0":
            s = head + tail
    try:
        value = Decimal(s)
    except InvalidOperation:
        return None
    return -value if negative else value


def fmt(value):
    if value is None:
        return "—"
    q = value.quantize(Decimal("0.01")) if value != value.to_integral_value() else value.quantize(Decimal("1"))
    return f"{q:,}"


def load_rows(path):
    data = Path(path).read_bytes()
    if len(data) > MAX_INPUT_BYTES:
        raise ValueError(f"CSV quá lớn (>{MAX_INPUT_BYTES} byte). Chia nhỏ theo kỳ/bảng.")
    text = data.decode("utf-8-sig", errors="strict")
    reader = csv.DictReader(io.StringIO(text))
    if not reader.fieldnames:
        raise ValueError("CSV trống hoặc thiếu dòng tiêu đề cột.")
    cols = {c.strip().lower() for c in reader.fieldnames if c}
    missing = REQUIRED_COLUMNS - cols
    if missing:
        raise ValueError(f"CSV thiếu cột bắt buộc: {sorted(missing)}. Cần: {sorted(REQUIRED_COLUMNS)}.")
    rows = []
    for raw in reader:
        if len(rows) >= MAX_ROWS:
            raise ValueError(f"CSV quá nhiều dòng (>{MAX_ROWS}). Chia nhỏ.")
        row = {(k or "").strip().lower(): (v or "").strip() for k, v in raw.items() if k}
        if not any(row.values()):
            continue
        rows.append(row)
    if not rows:
        raise ValueError("CSV không có dòng dữ liệu.")
    return rows


def check(rows, variance_pct=DEFAULT_VARIANCE_PCT):
    findings, questions = [], []

    def add(level, code, msg):
        findings.append((level, code, msg))

    seen = {}
    by_code_period = {}
    periods = []
    units = set()
    for i, row in enumerate(rows, start=2):
        code = row.get("code", "").strip().lower()
        period = row.get("period", "").strip()
        value_raw = row.get("value", "")
        if value_raw.lstrip().startswith(("=", "+", "@")) and parse_number(value_raw) is None:
            add("WARN", "FORMULA_LIKE_VALUE", f"Dòng {i}: giá trị trông giống công thức bảng tính, không tính. Nhập số thuần.")
        value = parse_number(value_raw)
        if not code or not period:
            add("BLOCK", "MISSING_CODE_PERIOD", f"Dòng {i}: thiếu code hoặc period.")
            continue
        if period not in periods:
            periods.append(period)
        if value is None:
            add("BLOCK", "BAD_NUMBER", f"Dòng {i} ({esc(code)}/{esc(period)}): không đọc được số '{esc(value_raw)}'.")
            continue
        key = (code, period)
        if key in seen:
            add("BLOCK", "DUPLICATE_ROW", f"Trùng {esc(code)} kỳ {esc(period)} ở dòng {seen[key]} và {i}; giữ một số duy nhất, ghi rõ nguồn.")
        seen[key] = i
        by_code_period[key] = (value, row)
        if row.get("unit"):
            units.add(row["unit"].strip().lower())
        else:
            add("WARN", "MISSING_UNIT", f"Dòng {i} ({esc(code)}/{esc(period)}): thiếu đơn vị (vd triệu đồng).")
        if not row.get("source_page") or not row.get("source_table"):
            add("WARN", "MISSING_SOURCE", f"Dòng {i} ({esc(code)}/{esc(period)}): thiếu trang/bảng nguồn — không truy vết được.")
            questions.append(f"Số {code} kỳ {period} lấy ở trang/bảng nào của báo cáo gốc?")
        if code not in KNOWN_CODES:
            add("INFO", "CUSTOM_CODE", f"Dòng {i}: code tự đặt '{esc(code)}' — chỉ đối chiếu biến động, không tính tỷ lệ chuẩn.")
    if len(units) > 1:
        add("WARN", "UNIT_MISMATCH", f"Nhiều đơn vị trong một CSV: {sorted(esc(u) for u in units)}. Quy về một đơn vị trước khi so sánh.")

    periods_sorted = sorted(periods)
    variances = []
    if len(periods_sorted) >= 2:
        old, new = periods_sorted[-2], periods_sorted[-1]
        codes = sorted({c for c, p in by_code_period if p in (old, new)})
        for code in codes:
            if (code, old) not in by_code_period or (code, new) not in by_code_period:
                add("WARN", "MISSING_PERIOD_VALUE", f"{esc(code)}: thiếu số ở một trong hai kỳ {esc(old)}/{esc(new)}, không so được.")
                continue
            ov = by_code_period[(code, old)][0]
            nv = by_code_period[(code, new)][0]
            diff = nv - ov
            pct = None if ov == 0 else (diff / abs(ov) * Decimal("100"))
            variances.append((code, old, new, ov, nv, diff, pct))
            if pct is not None and abs(pct) >= variance_pct:
                add("WARN", "LARGE_VARIANCE", f"{esc(code)}: {esc(old)}→{esc(new)} đổi {fmt(diff)} ({pct.quantize(Decimal('0.1'))}%), vượt ngưỡng {variance_pct}%.")
                questions.append(f"Vì sao {code} đổi {pct.quantize(Decimal('0.1'))}% giữa {old} và {new}? Đối chiếu thuyết minh trang/bảng nguồn.")
            if ov == 0 and nv != 0:
                add("WARN", "FROM_ZERO", f"{esc(code)}: kỳ {esc(old)} bằng 0, kỳ {esc(new)} là {fmt(nv)}; phần trăm không tính được, cần giải thích.")
    else:
        add("INFO", "ONE_PERIOD", "Chỉ có một kỳ: không tính biến động. Thêm kỳ trước để đối chiếu.")

    # Kiểm tra đẳng thức trong từng kỳ
    for period in periods_sorted:
        def val(code):
            item = by_code_period.get((code, period))
            return item[0] if item else None
        assets, liab, equity = val("total_assets"), val("total_liabilities"), val("equity")
        if None not in (assets, liab, equity):
            gap = assets - (liab + equity)
            base = max(abs(assets), Decimal("1"))
            if abs(gap) / base * Decimal("100") > IDENTITY_TOLERANCE_PCT:
                add("BLOCK", "BALANCE_IDENTITY", f"Kỳ {esc(period)}: Tổng tài sản {fmt(assets)} ≠ Nợ {fmt(liab)} + Vốn {fmt(equity)} (lệch {fmt(gap)}). Kiểm tra nhập liệu/đơn vị/trang nguồn.")
                questions.append(f"Kỳ {period}: vì sao tài sản lệch nợ+vốn {fmt(gap)}? Số nào nhập sai hoặc khác đơn vị?")
        rev, cogs, gross = val("revenue"), val("cogs"), val("gross_profit")
        if None not in (rev, cogs, gross):
            gap = gross - (rev - cogs)
            base = max(abs(rev), Decimal("1"))
            if abs(gap) / base * Decimal("100") > IDENTITY_TOLERANCE_PCT:
                add("WARN", "GROSS_IDENTITY", f"Kỳ {esc(period)}: Lãi gộp {fmt(gross)} ≠ Doanh thu {fmt(rev)} − Giá vốn {fmt(cogs)} (lệch {fmt(gap)}).")

    # Tỷ lệ kỳ mới nhất
    ratios = []
    if periods_sorted:
        latest = periods_sorted[-1]
        def v(code):
            item = by_code_period.get((code, latest))
            return item[0] if item else None
        def ratio(name, num, den, as_pct=False):
            if num is None or den is None:
                return
            if den == 0:
                add("WARN", "ZERO_DENOMINATOR", f"Tỷ lệ {esc(name)} kỳ {esc(latest)}: mẫu số bằng 0, không tính được.")
                return
            r = num / den * (Decimal("100") if as_pct else Decimal("1"))
            ratios.append((name, latest, r, as_pct))
        ratio("Thanh toán hiện hành (TS ngắn hạn / Nợ ngắn hạn)", v("current_assets"), v("current_liabilities"))
        ratio("Biên lãi gộp (Lãi gộp / Doanh thu)", v("gross_profit"), v("revenue"), as_pct=True)
        ratio("Biên lãi ròng (Lãi ròng / Doanh thu)", v("net_income"), v("revenue"), as_pct=True)
        ratio("Nợ / Tổng tài sản", v("total_liabilities"), v("total_assets"), as_pct=True)
        ratio("Dòng tiền HĐKD / Lãi ròng", v("operating_cash_flow"), v("net_income"))
    return findings, variances, ratios, questions, periods_sorted


def verdict(findings):
    if any(level == "BLOCK" for level, _, _ in findings):
        return "CÓ SỐ CHƯA KHỚP — sửa trước khi dùng"
    if any(level == "WARN" for level, _, _ in findings):
        return "CẦN GIẢI THÍCH THÊM"
    return "KHÔNG THẤY LỆCH THEO CÁC PHÉP KIỂM NÀY (không phải kết luận kiểm toán)"


def render(rows, findings, variances, ratios, questions, periods):
    lines = [
        "# Báo cáo đối chiếu số liệu tài chính (từ CSV tự nhập)",
        "",
        "> Chỉ đối chiếu số học, biến động và tỷ lệ từ CSV bạn cung cấp.",
        "> Đây không phải kết luận kiểm toán, không phải khuyến nghị đầu tư/mua/bán.",
        "> Mọi số cần truy lại trang/bảng nguồn trong báo cáo gốc trước khi dùng.",
        "",
        f"**Kết luận: {verdict(findings)}**",
        "",
        f"- Số dòng dữ liệu: {len(rows)}",
        f"- Các kỳ: {', '.join(esc(p) for p in periods) or '(không có)'}",
        "",
        "## Phát hiện",
        "",
    ]
    lines += [f"- [{lvl}] `{code}` — {msg}" for lvl, code, msg in findings] or ["- Không có phát hiện nào."]
    lines += ["", "## Biến động hai kỳ gần nhất", ""]
    if variances:
        lines += ["| Chỉ tiêu | Kỳ trước | Kỳ này | Chênh | % |", "|---|---:|---:|---:|---:|"]
        for code, old, new, ov, nv, diff, pct in variances:
            pct_s = "—" if pct is None else f"{pct.quantize(Decimal('0.1'))}%"
            lines.append(f"| {esc(code)} ({esc(old)}→{esc(new)}) | {fmt(ov)} | {fmt(nv)} | {fmt(diff)} | {pct_s} |")
    else:
        lines.append("Chưa đủ hai kỳ để tính biến động.")
    lines += ["", "## Tỷ lệ kỳ mới nhất", ""]
    if ratios:
        for name, period, r, as_pct in ratios:
            suffix = "%" if as_pct else " lần"
            lines.append(f"- {esc(name)} kỳ {esc(period)}: {r.quantize(Decimal('0.01'))}{suffix}")
    else:
        lines.append("Chưa đủ chỉ tiêu chuẩn để tính tỷ lệ.")
    lines += ["", "## Câu hỏi kiểm chứng (hỏi nguồn số liệu, không tự suy diễn)", ""]
    lines += [f"- {esc(q)}" for q in dict.fromkeys(questions)] or ["- Đối chiếu ngẫu nhiên vài số với trang/bảng gốc; ghi lại trang đã kiểm."]
    lines += ["", "## Truy nguồn", "",
              "Mỗi dòng CSV cần source_page + source_table. Dòng nào thiếu, bổ sung từ báo cáo gốc rồi chạy lại.", ""]
    return "\n".join(lines)


def main(argv=None):
    ap = argparse.ArgumentParser(description="Đối chiếu số liệu tài chính từ CSV tự nhập.")
    ap.add_argument("input", help="File CSV (code,item,period,value,unit,source_page,source_table)")
    ap.add_argument("--out", required=True, help="File báo cáo Markdown sẽ ghi")
    ap.add_argument("--force", action="store_true", help="Cho phép ghi đè báo cáo cũ")
    ap.add_argument("--variance-pct", default=str(DEFAULT_VARIANCE_PCT),
                    help="Ngưỡng %% biến động cần giải thích (mặc định 10)")
    ap.add_argument("--fail-on-block", action="store_true", help="Trả mã 1 nếu có điểm BLOCK")
    args = ap.parse_args(argv)
    inp, out = Path(args.input), Path(args.out)
    try:
        threshold = Decimal(str(args.variance_pct))
        if threshold < 0:
            raise ValueError("Ngưỡng biến động không được âm.")
        if inp.resolve() == out.resolve():
            print("Lỗi: file báo cáo không được trùng file đầu vào.", file=sys.stderr)
            return 2
        if out.exists() and not args.force:
            print("Lỗi: file báo cáo đã tồn tại. Chọn tên khác hoặc thêm --force.", file=sys.stderr)
            return 2
        rows = load_rows(inp)
        findings, variances, ratios, questions, periods = check(rows, threshold)
        out.write_text(render(rows, findings, variances, ratios, questions, periods), encoding="utf-8")
    except (OSError, ValueError, UnicodeDecodeError, InvalidOperation) as exc:
        print(f"Lỗi: {exc}", file=sys.stderr)
        return 2
    print(verdict(findings))
    if args.fail_on_block and any(level == "BLOCK" for level, _, _ in findings):
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
