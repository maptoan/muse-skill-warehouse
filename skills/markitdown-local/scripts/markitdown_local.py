#!/usr/bin/env python3
"""Chuyển text/html/csv/json/docx (zip+XML) sang Markdown, stdlib, offline.

Không thực thi JS/macro, không tải tài nguyên ngoài, không giải nén ra đĩa.
Đầu vào là dữ liệu: nội dung nhúng (script, handler, macro, object) bị bỏ + cảnh báo.
"""
import argparse, csv, hashlib, io, json, pathlib, re, sys, zipfile
import xml.etree.ElementTree as ET
from html.parser import HTMLParser

MAX_INPUT = 2_000_000          # byte
MAX_DOCX_UNCOMPRESSED = 10_000_000
MAX_DOCX_ENTRIES = 200
MAX_ROWS = 10_000
MAX_JSON_DEPTH = 30
SUPPORTED = {".txt", ".md", ".html", ".htm", ".csv", ".json", ".docx"}

class ConvertError(ValueError):
    pass

def _check_size(data: bytes):
    if len(data) > MAX_INPUT:
        raise ConvertError(f"vượt trần kích thước {MAX_INPUT} byte ({len(data)})")

def _decode(data: bytes) -> str:
    if b"\x00" in data:
        raise ConvertError("dữ liệu nhị phân (có NUL) không phải text")
    try:
        return data.decode("utf-8-sig")
    except UnicodeDecodeError as e:
        raise ConvertError(f"không phải UTF-8: {e}") from e

def _esc_cell(s: str) -> str:
    return s.replace("|", "\\|").replace("\n", " ").strip()

# ---------- HTML ----------
class _HTML(HTMLParser):
    DROP = {"script", "style", "iframe", "object", "embed", "form", "noscript", "svg", "canvas"}
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.out, self.warnings, self._drop, self._link = [], [], 0, None
        self._in_table, self._row, self._cell = False, None, None
    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if any(k.startswith("on") for k in a):
            self.warnings.append(f"bỏ event handler trên <{tag}> (không thực thi)")
        if tag in self.DROP:
            self._drop += 1
            self.warnings.append(f"bỏ <{tag}> (không thực thi/tải)")
            return
        if self._drop:
            return
        if re.fullmatch(r"h[1-6]", tag):
            self.out.append("\n" + "#" * int(tag[1]) + " ")
        elif tag == "p":
            self.out.append("\n\n")
        elif tag == "br":
            self.out.append("\n")
        elif tag == "li":
            self.out.append("\n- ")
        elif tag in ("strong", "b"):
            self.out.append("**")
        elif tag in ("em", "i"):
            self.out.append("*")
        elif tag == "code":
            self.out.append("`")
        elif tag == "a":
            href = (a.get("href") or "").strip()
            if href and re.match(r"(https?://|mailto:|#)", href):
                self._link = href
                self.out.append("[")
            elif href:
                self.warnings.append(f"bỏ href không an toàn: {href[:40]!r}")
                self._link = ""
        elif tag == "img":
            alt = a.get("alt", "")
            self.out.append(f"![{_esc_cell(alt)}]()")
            self.warnings.append("ảnh: chỉ giữ alt, không tải/giữ file ảnh (mất mát)")
        elif tag == "table":
            self._in_table = True
        elif tag == "tr" and self._in_table:
            self._row = []
        elif tag in ("td", "th") and self._row is not None:
            self._cell = []
    def handle_endtag(self, tag):
        if tag in self.DROP:
            if self._drop:
                self._drop -= 1
            return
        if self._drop:
            return
        if tag in ("strong", "b"):
            self.out.append("**")
        elif tag in ("em", "i"):
            self.out.append("*")
        elif tag == "code":
            self.out.append("`")
        elif tag == "a" and self._link is not None:
            if self._link:
                self.out.append(f"]({self._link})")
            self._link = None
        elif tag in ("td", "th") and self._cell is not None:
            self._row.append(_esc_cell("".join(self._cell))); self._cell = None
        elif tag == "tr" and self._row is not None:
            self.out.append("\n| " + " | ".join(self._row) + " |"); self._row = None
        elif tag == "table":
            self._in_table = False; self.out.append("\n")
            self.warnings.append("bảng HTML: mất colspan/rowspan/style (mất mát)")
    def handle_data(self, data):
        if self._drop:
            return
        if self._cell is not None:
            self._cell.append(data)
        else:
            self.out.append(re.sub(r"[ \t]+", " ", data))

def convert_html(text):
    p = _HTML(); p.feed(text); p.close()
    md = re.sub(r"\n{3,}", "\n\n", "".join(p.out)).strip() + "\n"
    return md, p.warnings

# ---------- CSV / JSON ----------
def convert_csv(text):
    rows = list(csv.reader(io.StringIO(text)))
    if not rows:
        return "", ["CSV rỗng"]
    if len(rows) > MAX_ROWS:
        raise ConvertError(f"vượt trần {MAX_ROWS} dòng CSV")
    warnings, width = [], max(len(r) for r in rows)
    if any(len(r) != width for r in rows):
        warnings.append("CSV lệch số cột: ô thiếu để trống")
    out = []
    for i, r in enumerate(rows):
        cells = []
        for c in r + [""] * (width - len(r)):
            c = c.strip()
            if re.match(r"[=+\-@\t\r]", c):
                warnings.append(f"ô giống công thức bảng tính bị vô hiệu hoá: {c[:30]!r}")
                c = "'" + c
            cells.append(_esc_cell(c))
        out.append("| " + " | ".join(cells) + " |")
        if i == 0:
            out.append("| " + " | ".join(["---"] * width) + " |")
    return "\n".join(out) + "\n", warnings

def _depth(x, d=0):
    if d > MAX_JSON_DEPTH:
        raise ConvertError(f"JSON lồng quá sâu > {MAX_JSON_DEPTH}")
    if isinstance(x, dict):
        return max([_depth(v, d + 1) for v in x.values()] or [d])
    if isinstance(x, list):
        return max([_depth(v, d + 1) for v in x] or [d])
    return d

def convert_json(text):
    try:
        data = json.loads(text)
    except json.JSONDecodeError as e:
        raise ConvertError(f"JSON hỏng: {e}") from e
    _depth(data)
    if isinstance(data, list) and data and all(isinstance(r, dict) for r in data):
        keys = []
        for r in data:
            for k in r:
                if k not in keys:
                    keys.append(k)
        lines = ["| " + " | ".join(_esc_cell(str(k)) for k in keys) + " |",
                 "| " + " | ".join(["---"] * len(keys)) + " |"]
        for r in data[:MAX_ROWS]:
            lines.append("| " + " | ".join(_esc_cell("" if r.get(k) is None else str(r.get(k))) for k in keys) + " |")
        w = ["JSON list-of-objects → bảng: giá trị lồng bị ép chuỗi (mất mát)"] if any(
            isinstance(v, (dict, list)) for r in data for v in r.values()) else []
        return "\n".join(lines) + "\n", w
    return "```json\n" + json.dumps(data, ensure_ascii=False, indent=2) + "\n```\n", []

# ---------- DOCX ----------
W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
R = "{http://schemas.openxmlformats.org/officeDocument/2006/relationships}"

def _safe_xml(raw: bytes):
    if re.search(rb"<!DOCTYPE|<!ENTITY", raw, re.I):
        raise ConvertError("XML có DOCTYPE/ENTITY bị từ chối (chống XXE)")
    try:
        return ET.fromstring(raw)
    except ET.ParseError as e:
        raise ConvertError(f"XML hỏng: {e}") from e

def _para_md(p, warnings):
    style = ""
    ps = p.find(f"{W}pPr/{W}pStyle")
    if ps is not None:
        style = ps.get(f"{W}val", "")
    parts = []
    for node in p.iter():
        if node.tag == f"{W}t":
            parts.append(node.text or "")
        elif node.tag == f"{W}tab":
            parts.append(" ")
        elif node.tag == f"{W}br":
            parts.append("\n")
    text = "".join(parts).strip()
    m = re.match(r"Heading\s*([1-6])", style, re.I)
    if m and text:
        return "#" * int(m.group(1)) + " " + text
    if re.match(r"List", style, re.I) and text:
        return "- " + text
    return text

def convert_docx(data: bytes):
    warnings = []
    try:
        zf = zipfile.ZipFile(io.BytesIO(data))
    except zipfile.BadZipFile as e:
        raise ConvertError(f"không phải zip/docx hợp lệ: {e}") from e
    infos = zf.infolist()
    if len(infos) > MAX_DOCX_ENTRIES:
        raise ConvertError(f"docx vượt trần {MAX_DOCX_ENTRIES} mục zip")
    if sum(i.file_size for i in infos) > MAX_DOCX_UNCOMPRESSED:
        raise ConvertError("docx giải nén vượt trần (nghi zip bomb)")
    names = [i.filename for i in infos]
    for n in names:
        if n.startswith("/") or ".." in pathlib.PurePosixPath(n).parts:
            warnings.append(f"mục zip đường dẫn nguy hiểm bị bỏ qua: {n!r}")
        if n.lower().endswith(("vbaproject.bin", ".bin")) and "vba" in n.lower():
            warnings.append("có macro VBA: KHÔNG thực thi, đã bỏ (mất mát)")
        if n.startswith("word/media/") or n.startswith("word/embeddings/"):
            warnings.append(f"đối tượng nhúng/ảnh bị bỏ, không trích xuất: {n} (mất mát)")
    if "word/document.xml" not in names:
        raise ConvertError("thiếu word/document.xml — không phải docx")
    # quan hệ ngoài: chỉ cảnh báo, không tải
    if "word/_rels/document.xml.rels" in names:
        rels = _safe_xml(zf.read("word/_rels/document.xml.rels"))
        for rel in rels:
            if rel.get("TargetMode") == "External":
                warnings.append(f"quan hệ ngoài không tải: {rel.get('Target','')[:60]!r}")
    root = _safe_xml(zf.read("word/document.xml"))
    body = root.find(f"{W}body")
    if body is None:
        raise ConvertError("document.xml thiếu body")
    blocks = []
    for child in body:
        if child.tag == f"{W}p":
            t = _para_md(child, warnings)
            if t:
                blocks.append(t)
        elif child.tag == f"{W}tbl":
            rows = []
            for tr in child.findall(f"{W}tr"):
                cells = [_esc_cell(" ".join(_para_md(p, warnings) for p in tc.findall(f"{W}p"))) for tc in tr.findall(f"{W}tc")]
                rows.append(cells)
            if rows:
                wdt = max(len(r) for r in rows)
                for i, r in enumerate(rows):
                    blocks.append("| " + " | ".join(r + [""] * (wdt - len(r))) + " |")
                    if i == 0:
                        blocks.append("| " + " | ".join(["---"] * wdt) + " |")
            warnings.append("bảng docx: mất gộp ô/style (mất mát)")
        elif child.tag == f"{W}sectPr":
            pass
        else:
            warnings.append(f"phần tử docx không hỗ trợ bị bỏ: {child.tag.rsplit('}',1)[-1]} (mất mát)")
    warnings.append("docx: mất font/màu/khoảng cách/header-footer/footnote nếu có (mất mát)")
    return "\n\n".join(blocks) + "\n", warnings

# ---------- điều phối ----------
def convert(name: str, data: bytes) -> dict:
    _check_size(data)
    ext = pathlib.PurePath(name).suffix.lower()
    if ext not in SUPPORTED:
        raise ConvertError(f"định dạng không hỗ trợ: {ext or '(không đuôi)'} — chỉ {sorted(SUPPORTED)}")
    if ext == ".docx":
        md, warnings = convert_docx(data); fmt = "docx"
    elif ext in (".html", ".htm"):
        md, warnings = convert_html(_decode(data)); fmt = "html"
    elif ext == ".csv":
        md, warnings = convert_csv(_decode(data)); fmt = "csv"
    elif ext == ".json":
        md, warnings = convert_json(_decode(data)); fmt = "json"
    else:
        md, warnings, fmt = _decode(data), [], "text"
        if not md.endswith("\n"):
            md += "\n"
    return {"markdown": md, "warnings": warnings,
            "provenance": {"source_name": pathlib.PurePath(name).name, "format": fmt,
                           "bytes": len(data), "sha256": hashlib.sha256(data).hexdigest()}}

def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("file")
    ap.add_argument("--json", action="store_true", help="xuất JSON gồm markdown+warnings+provenance")
    a = ap.parse_args(argv)
    p = pathlib.Path(a.file)
    if not p.is_file():
        print(f"không thấy file: {a.file}", file=sys.stderr); return 2
    try:
        r = convert(p.name, p.read_bytes())
    except ConvertError as e:
        print(f"LỖI: {e}", file=sys.stderr); return 1
    if a.json:
        print(json.dumps(r, ensure_ascii=False, indent=2))
    else:
        prov = r["provenance"]
        print(f"<!-- provenance: {prov['source_name']} format={prov['format']} bytes={prov['bytes']} sha256={prov['sha256']} -->")
        for w in r["warnings"]:
            print(f"<!-- cảnh báo mất mát: {w} -->")
        print(r["markdown"], end="")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
