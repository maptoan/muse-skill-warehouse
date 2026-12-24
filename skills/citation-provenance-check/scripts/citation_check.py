#!/usr/bin/env python3
"""Đối chiếu trích dẫn/số liệu về nguồn khai báo, stdlib offline.

Trạng thái: VERIFIED / MISMATCH / UNTRACEABLE (không có nguồn) /
UNVERIFIABLE (nguồn khai báo nhưng không cấp text để đối chiếu).
Không truy được thì đánh dấu, tuyệt đối không bịa nguồn.
"""
import argparse, hashlib, json, pathlib, re, sys, unicodedata

MAX_SOURCES, MAX_CLAIMS, MAX_TEXT = 1_000, 5_000, 200_000
NUM_RE = re.compile(r"(?<![\d.,])\d{1,3}(?:[.,]\d{3})+(?:[.,]\d+)?|(?<![\d.,])\d+(?:[.,]\d+)?%?")
YEAR_RE = re.compile(r"^(19|20)\d{2}$")

class CitationError(ValueError):
    pass

def norm(s: str) -> str:
    return re.sub(r"\s+", " ", unicodedata.normalize("NFC", s)).strip().casefold()

def _num_value(raw: str):
    s = raw.rstrip("%")
    if re.fullmatch(r"\d{1,3}([.,]\d{3})+", s):
        s = s.replace(".", "").replace(",", "")
    elif re.search(r",\d+$", s) and "." in s:
        s = s.replace(".", "").replace(",", ".")
    elif re.search(r"\.\d+$", s) and "," in s:
        s = s.replace(",", "")
    else:
        s = s.replace(",", ".")
    try:
        return float(s)
    except ValueError:
        return None

def numbers_in(text: str):
    out = []
    for m in NUM_RE.finditer(text):
        v = _num_value(m.group(0))
        if v is not None:
            out.append((m.group(0), v))
    return out

def check(data) -> dict:
    if not isinstance(data, dict):
        raise CitationError("đầu vào phải là object {sources, claims}")
    sources, claims = data.get("sources"), data.get("claims")
    if not isinstance(sources, list) or len(sources) > MAX_SOURCES:
        raise CitationError(f"sources phải là list ≤ {MAX_SOURCES}")
    if not isinstance(claims, list) or len(claims) > MAX_CLAIMS:
        raise CitationError(f"claims phải là list ≤ {MAX_CLAIMS}")
    src, issues = {}, []
    for s in sources:
        if not isinstance(s, dict) or not s.get("id"):
            raise CitationError("mỗi source cần id")
        if s["id"] in src:
            issues.append({"level": "error", "code": "DUPLICATE_SOURCE", "message": f"id nguồn trùng: {s['id']}"})
            continue
        text = s.get("text", "")
        if not isinstance(text, str) or len(text) > MAX_TEXT:
            raise CitationError(f"source {s['id']}: text vượt trần")
        if not text and not s.get("locator"):
            issues.append({"level": "warning", "code": "SOURCE_NO_TEXT_NO_LOCATOR",
                           "message": f"nguồn {s['id']} không có text lẫn locator — không truy được"})
        if text and s.get("sha256"):
            actual = hashlib.sha256(text.encode("utf-8")).hexdigest()
            if actual != str(s["sha256"]).lower():
                issues.append({"level": "error", "code": "HASH_MISMATCH",
                               "message": f"nguồn {s['id']}: sha256 khai báo không khớp text cấp"})
        src[s["id"]] = {**s, "text": text, "_norm": norm(text),
                        "_nums": {v for _, v in numbers_in(text)}}
    results = []
    for c in claims:
        if not isinstance(c, dict) or not c.get("id") or not isinstance(c.get("text", ""), str):
            raise CitationError("mỗi claim cần id + text")
        cids = c.get("citation_ids") or []
        if not isinstance(cids, list):
            raise CitationError(f"claim {c['id']}: citation_ids phải là list")
        reasons, status = [], None
        missing = [x for x in cids if x not in src]
        if missing:
            status = "UNTRACEABLE"; reasons.append(f"trích dẫn trỏ nguồn không khai báo: {missing}")
        if not cids:
            status = "UNTRACEABLE"; reasons.append("claim không có trích dẫn")
        cited = [src[x] for x in cids if x in src]
        quote = c.get("quote")
        if quote:
            if not cited:
                status = status or "UNTRACEABLE"
            elif all(not s["text"] for s in cited):
                status = status or "UNVERIFIABLE"; reasons.append("nguồn không cấp text, không đối chiếu được trích nguyên văn")
            elif not any(norm(str(quote)) in s["_norm"] for s in cited if s["text"]):
                status = "MISMATCH"; reasons.append("trích nguyên văn không tìm thấy trong nguồn đã cấp")
        # số liệu trong claim phải có trong nguồn trích (trừ năm đứng riêng vẫn kiểm)
        claim_nums = numbers_in(c["text"])
        if claim_nums and cited:
            if all(not s["text"] for s in cited):
                status = status or "UNVERIFIABLE"; reasons.append("có số liệu nhưng nguồn không cấp text để đối chiếu số")
            else:
                allowed = set().union(*[s["_nums"] for s in cited]) if cited else set()
                bad = [(raw, v) for raw, v in claim_nums if v not in allowed]
                if bad:
                    status = "MISMATCH"
                    reasons.append(f"số không có trong nguồn trích: {[r for r, _ in bad]}")
        elif claim_nums and not cited:
            reasons.append("claim có số liệu nhưng không nguồn — không truy được")
        results.append({"id": c["id"], "status": status or "VERIFIED", "reasons": reasons})
    summary = {k: sum(1 for r in results if r["status"] == k)
               for k in ("VERIFIED", "MISMATCH", "UNTRACEABLE", "UNVERIFIABLE")}
    return {"claims": results, "source_issues": issues, "summary": summary}

def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("input_json")
    a = ap.parse_args(argv)
    p = pathlib.Path(a.input_json)
    if not p.is_file() or p.stat().st_size > 2_000_000:
        print("file không tồn tại hoặc vượt trần", file=sys.stderr); return 2
    try:
        r = check(json.loads(p.read_text(encoding="utf-8")))
    except (CitationError, json.JSONDecodeError) as e:
        print(f"LỖI: {e}", file=sys.stderr); return 1
    print(json.dumps(r, ensure_ascii=False, indent=2))
    bad = r["summary"]["MISMATCH"] + r["summary"]["UNTRACEABLE"]
    return 1 if bad or any(i["level"] == "error" for i in r["source_issues"]) else 0

if __name__ == "__main__":
    raise SystemExit(main())
