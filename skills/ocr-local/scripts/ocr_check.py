#!/usr/bin/env python3
"""Đo CER/WER + kiểm trường nhạy (tiền/ngày/ID) trên text OCR đầu vào, stdlib offline.

KHÔNG cài/chạy engine OCR. Đầu vào là text tham chiếu + text OCR (người dùng cấp).
Trường nhạy sai/thiếu/thừa luôn gắn cờ REVIEW, không tự sửa.
"""
import argparse, datetime, json, pathlib, re, sys, unicodedata

MAX_CHARS = 20_000
MAX_DP_CELLS = 4_000_000
CER_GATE = 0.05

class OcrError(ValueError):
    pass

def normalize(text: str) -> str:
    return re.sub(r"\s+", " ", unicodedata.normalize("NFC", text)).strip()

def levenshtein(a, b) -> int:
    if len(a) * max(len(b), 1) > MAX_DP_CELLS or len(b) * max(len(a), 1) > MAX_DP_CELLS:
        raise OcrError("vượt trần tính khoảng cách chỉnh sửa — chia nhỏ mẫu")
    prev = list(range(len(b) + 1))
    for i, ca in enumerate(a, 1):
        cur = [i]
        for j, cb in enumerate(b, 1):
            cur.append(min(prev[j] + 1, cur[j - 1] + 1, prev[j - 1] + (ca != cb)))
        prev = cur
    return prev[-1]

def cer_wer(reference: str, hypothesis: str) -> dict:
    ref, hyp = normalize(reference), normalize(hypothesis)
    if not ref:
        raise OcrError("text tham chiếu rỗng")
    cer = levenshtein(ref, hyp) / len(ref)
    rw, hw = ref.split(), hyp.split()
    wer = levenshtein(rw, hw) / max(len(rw), 1)
    return {"cer": round(cer, 6), "wer": round(wer, 6),
            "ref_chars": len(ref), "hyp_chars": len(hyp),
            "gate_cer_le_5pct": cer <= CER_GATE}

# ---------- trường nhạy ----------
MONEY_RE = re.compile(r"(?<![\d.,])(\d{1,3}(?:[.,]\d{3})+(?:[.,]\d{1,2})?|\d+(?:[.,]\d{1,2})?)\s*(đ|VND|vnđ|USD|\$|€)(?![A-Za-z])", re.I)
DATE_RE = re.compile(r"\b(\d{1,2})[/\-.](\d{1,2})[/\-.](\d{4})\b")
ID_LABEL_RE = re.compile(r"(?:CCCD|CMND|số\s*ID|ID|mã\s*số)\s*[:#]?\s*([0-9OIl]{6,15})", re.I)
BARE_ID_RE = re.compile(r"(?<!\d)(\d{12})(?!\d)")

def _money_value(raw: str):
    # VN: 1.234.567,89 ; EN: 1,234,567.89 — phân biệt theo dấu thập phân cuối
    s = raw
    if re.search(r",\d{1,2}$", s) and s.count(".") >= 1:
        s = s.replace(".", "").replace(",", ".")
    elif re.search(r"\.\d{1,2}$", s) and s.count(",") >= 1:
        s = s.replace(",", "")
    elif re.fullmatch(r"\d{1,3}([.,]\d{3})+", s):
        s = s.replace(".", "").replace(",", "")
    else:
        s = s.replace(",", ".")
    try:
        return float(s)
    except ValueError:
        return None

def extract_fields(text: str) -> dict:
    money = [{"raw": m.group(0).strip(), "value": _money_value(m.group(1)),
              "currency": m.group(2).upper()} for m in MONEY_RE.finditer(text)]
    dates = []
    for m in DATE_RE.finditer(text):
        d, mo, y = int(m.group(1)), int(m.group(2)), int(m.group(3))
        try:
            iso = datetime.date(y, mo, d).isoformat(); valid = True
        except ValueError:
            iso, valid = None, False
        dates.append({"raw": m.group(0), "iso": iso, "valid_calendar": valid})
    ids = [{"raw": m.group(1), "confusable": bool(re.search(r"[OIl]", m.group(1)))}
           for m in ID_LABEL_RE.finditer(text)]
    seen = {i["raw"] for i in ids}
    ids += [{"raw": m.group(1), "confusable": False}
            for m in BARE_ID_RE.finditer(text) if m.group(1) not in seen]
    return {"money": money, "dates": dates, "ids": ids}

def check_fields(reference: str, hypothesis: str) -> dict:
    rf, hf = extract_fields(reference), extract_fields(hypothesis)
    flags = []
    def compare(kind, key):
        r = [x[key] for x in rf[kind]]; h = [x[key] for x in hf[kind]]
        if r != h:
            flags.append({"field": kind, "level": "REVIEW",
                          "message": f"{kind} không khớp: tham chiếu={r} OCR={h} — kiểm tay, không tự sửa"})
    compare("money", "value"); compare("dates", "iso"); compare("ids", "raw")
    for d in hf["dates"]:
        if not d["valid_calendar"]:
            flags.append({"field": "dates", "level": "REVIEW",
                          "message": f"ngày OCR không tồn tại trên lịch: {d['raw']}"})
    for i in hf["ids"]:
        if i["confusable"]:
            flags.append({"field": "ids", "level": "REVIEW",
                          "message": f"ID chứa ký tự dễ nhầm O/I/l: {i['raw']}"})
    return {"reference_fields": rf, "hypothesis_fields": hf, "flags": flags,
            "sensitive_ok": not flags}

def evaluate(reference: str, hypothesis: str) -> dict:
    for name, t in (("reference", reference), ("hypothesis", hypothesis)):
        if not isinstance(t, str) or len(t) > MAX_CHARS:
            raise OcrError(f"{name}: phải là chuỗi ≤ {MAX_CHARS} ký tự")
    m = cer_wer(reference, hypothesis)
    f = check_fields(reference, hypothesis)
    verdict = "PASS" if (m["gate_cer_le_5pct"] and f["sensitive_ok"]) else "REVIEW"
    return {**m, **f, "verdict": verdict,
            "note": "CER≤5% chỉ là cổng mẫu sạch; trường nhạy gắn cờ thì luôn REVIEW dù CER thấp"}

def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("pair_json", help='file JSON {"reference": "...", "hypothesis": "..."}')
    a = ap.parse_args(argv)
    p = pathlib.Path(a.pair_json)
    if not p.is_file() or p.stat().st_size > 200_000:
        print("file không tồn tại hoặc vượt trần", file=sys.stderr); return 2
    try:
        data = json.loads(p.read_text(encoding="utf-8"))
        r = evaluate(data["reference"], data["hypothesis"])
    except (OcrError, KeyError, TypeError, json.JSONDecodeError) as e:
        print(f"LỖI: {e}", file=sys.stderr); return 1
    print(json.dumps(r, ensure_ascii=False, indent=2))
    return 0 if r["verdict"] == "PASS" else 1

if __name__ == "__main__":
    raise SystemExit(main())
