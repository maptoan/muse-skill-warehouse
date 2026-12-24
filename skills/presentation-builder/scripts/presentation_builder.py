#!/usr/bin/env python3
"""Sinh PPTX tối thiểu bằng zip/XML stdlib + QA tràn chữ heuristic, offline.

Giới hạn khai báo: layout cố định (tiêu đề + gạch đầu dòng), không ảnh/biểu đồ/
animation/hyperlink; QA tràn chữ là ước lượng theo số ký tự, KHÔNG phải render.
File sinh ra phải mở kiểm bằng PowerPoint/LibreOffice thật trước khi dùng chính thức.
"""
import argparse, io, json, pathlib, re, sys, zipfile
import xml.etree.ElementTree as ET
from xml.sax.saxutils import escape

MAX_SLIDES, MAX_BULLETS = 50, 10
TITLE_MAX, BULLET_MAX, SLIDE_CHARS_MAX = 60, 90, 600
BULLETS_SOFT = 6
MAX_INPUT = 500_000

class BuildError(ValueError):
    pass

def _check_text(s, where):
    if not isinstance(s, str):
        raise BuildError(f"{where}: phải là chuỗi")
    if any(ord(c) < 32 and c not in "\n\t" for c in s):
        raise BuildError(f"{where}: chứa ký tự điều khiển")
    return s.strip()

def validate_outline(data) -> list:
    """Trả danh sách issue {level, slide, message}; raise nếu cấu trúc hỏng."""
    if not isinstance(data, dict) or not isinstance(data.get("slides"), list):
        raise BuildError("outline phải là object có slides[]")
    slides = data["slides"]
    if not slides:
        raise BuildError("slides rỗng")
    if len(slides) > MAX_SLIDES:
        raise BuildError(f"vượt trần {MAX_SLIDES} slide")
    _check_text(data.get("title", ""), "title")
    issues = []
    for i, s in enumerate(slides, 1):
        if not isinstance(s, dict):
            raise BuildError(f"slide {i}: phải là object")
        title = _check_text(s.get("title", ""), f"slide {i} title")
        bullets = s.get("bullets", [])
        if not isinstance(bullets, list) or len(bullets) > MAX_BULLETS:
            raise BuildError(f"slide {i}: bullets phải là list ≤ {MAX_BULLETS}")
        bullets = [_check_text(b, f"slide {i} bullet") for b in bullets]
        if not title:
            issues.append({"level": "error", "slide": i, "message": "thiếu tiêu đề slide"})
        if len(title) > TITLE_MAX:
            issues.append({"level": "error", "slide": i, "message": f"tiêu đề {len(title)} ký tự > {TITLE_MAX} (tràn chữ)"})
        if len(bullets) > BULLETS_SOFT:
            issues.append({"level": "warning", "slide": i, "message": f"{len(bullets)} bullet > {BULLETS_SOFT} (dày)"})
        for b in bullets:
            if len(b) > BULLET_MAX:
                issues.append({"level": "error", "slide": i, "message": f"bullet {len(b)} ký tự > {BULLET_MAX} (tràn chữ): {b[:40]!r}…"})
            if re.search(r"https?://|www\.", b):
                issues.append({"level": "warning", "slide": i, "message": "bullet chứa URL: giữ dạng text, không tạo hyperlink"})
        total = len(title) + sum(len(b) for b in bullets)
        if total > SLIDE_CHARS_MAX:
            issues.append({"level": "error", "slide": i, "message": f"tổng {total} ký tự/slide > {SLIDE_CHARS_MAX} (tràn chữ)"})
        if not bullets:
            issues.append({"level": "warning", "slide": i, "message": "slide không có bullet"})
    return issues

# ---------- XML parts (cố định, escape mọi text người dùng) ----------
NS = ('xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" '
      'xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships" '
      'xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/main"')
REL_NS = "http://schemas.openxmlformats.org/package/2006/relationships"
CT_NS = "http://schemas.openxmlformats.org/package/2006/content-types"
RT = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"

def _txbox(sid, name, x, y, cx, cy, paras, sz):
    ps = "".join(
        f'<a:p><a:pPr lvl="0"/><a:r><a:rPr lang="vi-VN" sz="{sz}"/><a:t>{escape(t)}</a:t></a:r></a:p>'
        for t in paras) or '<a:p><a:endParaRPr lang="vi-VN"/></a:p>'
    return (f'<p:sp><p:nvSpPr><p:cNvPr id="{sid}" name="{name}"/><p:cNvSpPr/><p:nvPr/></p:nvSpPr>'
            f'<p:spPr><a:xfrm><a:off x="{x}" y="{y}"/><a:ext cx="{cx}" cy="{cy}"/></a:xfrm>'
            f'<a:prstGeom prst="rect"><a:avLst/></a:prstGeom></p:spPr>'
            f'<p:txBody><a:bodyPr wrap="square"><a:normAutofit/></a:bodyPr><a:lstStyle/>{ps}</p:txBody></p:sp>')

def _slide_xml(title, bullets):
    body = [f"• {b}" for b in bullets]
    shapes = _txbox(2, "Title", 457200, 274638, 8229600, 1143000, [title], 3200) + \
             _txbox(3, "Body", 457200, 1600200, 8229600, 4114800, body, 1800)
    return (f'<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n'
            f'<p:sld {NS}><p:cSld><p:spTree>'
            f'<p:nvGrpSpPr><p:cNvPr id="1" name=""/><p:cNvGrpSpPr/><p:nvPr/></p:nvGrpSpPr>'
            f'<p:grpSpPr><a:xfrm><a:off x="0" y="0"/><a:ext cx="0" cy="0"/>'
            f'<a:chOff x="0" y="0"/><a:chExt cx="0" cy="0"/></a:xfrm></p:grpSpPr>'
            f'{shapes}</p:spTree></p:cSld><p:clrMapOvr><a:masterClrMapping/></p:clrMapOvr></p:sld>')

THEME = f'''<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<a:theme xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" name="Office Theme"><a:themeElements><a:clrScheme name="Office"><a:dk1><a:sysClr val="windowText" lastClr="000000"/></a:dk1><a:lt1><a:sysClr val="window" lastClr="FFFFFF"/></a:lt1><a:dk2><a:srgbClr val="1F497D"/></a:dk2><a:lt2><a:srgbClr val="EEECE1"/></a:lt2><a:accent1><a:srgbClr val="4F81BD"/></a:accent1><a:accent2><a:srgbClr val="C0504D"/></a:accent2><a:accent3><a:srgbClr val="9BBB59"/></a:accent3><a:accent4><a:srgbClr val="8064A2"/></a:accent4><a:accent5><a:srgbClr val="4BACC6"/></a:accent5><a:accent6><a:srgbClr val="F79646"/></a:accent6><a:hlink><a:srgbClr val="0000FF"/></a:hlink><a:folHlink><a:srgbClr val="800080"/></a:folHlink></a:clrScheme><a:fontScheme name="Office"><a:majorFont><a:latin typeface="Calibri"/></a:majorFont><a:minorFont><a:latin typeface="Calibri"/></a:minorFont></a:fontScheme><a:fmtScheme name="Office"><a:fillStyleLst><a:solidFill><a:schemeClr val="phClr"/></a:solidFill><a:solidFill><a:schemeClr val="phClr"/></a:solidFill><a:solidFill><a:schemeClr val="phClr"/></a:solidFill></a:fillStyleLst><a:lnStyleLst><a:ln w="9525"><a:solidFill><a:schemeClr val="phClr"/></a:solidFill></a:ln><a:ln w="9525"><a:solidFill><a:schemeClr val="phClr"/></a:solidFill></a:ln><a:ln w="9525"><a:solidFill><a:schemeClr val="phClr"/></a:solidFill></a:ln></a:lnStyleLst><a:effectStyleLst><a:effectStyle><a:effectLst/></a:effectStyle><a:effectStyle><a:effectLst/></a:effectStyle><a:effectStyle><a:effectLst/></a:effectStyle></a:effectStyleLst><a:bgFillStyleLst><a:solidFill><a:schemeClr val="phClr"/></a:solidFill><a:solidFill><a:schemeClr val="phClr"/></a:solidFill><a:solidFill><a:schemeClr val="phClr"/></a:solidFill></a:bgFillStyleLst></a:fmtScheme></a:themeElements></a:theme>'''

MASTER = f'''<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<p:sldMaster {NS}><p:cSld><p:spTree><p:nvGrpSpPr><p:cNvPr id="1" name=""/><p:cNvGrpSpPr/><p:nvPr/></p:nvGrpSpPr><p:grpSpPr><a:xfrm><a:off x="0" y="0"/><a:ext cx="0" cy="0"/><a:chOff x="0" y="0"/><a:chExt cx="0" cy="0"/></a:xfrm></p:grpSpPr></p:spTree></p:cSld><p:clrMap bg1="lt1" tx1="dk1" bg2="lt2" tx2="dk2" accent1="accent1" accent2="accent2" accent3="accent3" accent4="accent4" accent5="accent5" accent6="accent6" hlink="hlink" folHlink="folHlink"/><p:sldLayoutIdLst><p:sldLayoutId id="2147483649" r:id="rId1"/></p:sldLayoutIdLst><p:txStyles><p:titleStyle/><p:bodyStyle/><p:otherStyle/></p:txStyles></p:sldMaster>'''

LAYOUT = f'''<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<p:sldLayout {NS} type="blank"><p:cSld name="Blank"><p:spTree><p:nvGrpSpPr><p:cNvPr id="1" name=""/><p:cNvGrpSpPr/><p:nvPr/></p:nvGrpSpPr><p:grpSpPr><a:xfrm><a:off x="0" y="0"/><a:ext cx="0" cy="0"/><a:chOff x="0" y="0"/><a:chExt cx="0" cy="0"/></a:xfrm></p:grpSpPr></p:spTree></p:cSld><p:clrMapOvr><a:masterClrMapping/></p:clrMapOvr></p:sldLayout>'''

def _rels(pairs):
    body = "".join(f'<Relationship Id="{i}" Type="{RT}/{t}" Target="{escape(tg)}"/>' for i, t, tg in pairs)
    return f'<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n<Relationships xmlns="{REL_NS}">{body}</Relationships>'

def build_pptx(data, allow_overflow=False) -> bytes:
    issues = validate_outline(data)
    errors = [i for i in issues if i["level"] == "error"]
    if errors and not allow_overflow:
        raise BuildError("QA tràn chữ/thiếu tiêu đề: " + "; ".join(e["message"] for e in errors))
    slides = data["slides"]; n = len(slides)
    overrides = "".join(
        f'<Override PartName="/ppt/slides/slide{i}.xml" ContentType="application/vnd.openxmlformats-officedocument.presentationml.slide+xml"/>'
        for i in range(1, n + 1))
    content_types = (f'<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n<Types xmlns="{CT_NS}">'
        '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'
        '<Default Extension="xml" ContentType="application/xml"/>'
        '<Override PartName="/ppt/presentation.xml" ContentType="application/vnd.openxmlformats-officedocument.presentationml.presentation.main+xml"/>'
        '<Override PartName="/ppt/slideMasters/slideMaster1.xml" ContentType="application/vnd.openxmlformats-officedocument.presentationml.slideMaster+xml"/>'
        '<Override PartName="/ppt/slideLayouts/slideLayout1.xml" ContentType="application/vnd.openxmlformats-officedocument.presentationml.slideLayout+xml"/>'
        '<Override PartName="/ppt/theme/theme1.xml" ContentType="application/vnd.openxmlformats-officedocument.theme+xml"/>'
        '<Override PartName="/docProps/core.xml" ContentType="application/vnd.openxmlformats-package.core-properties+xml"/>'
        f'{overrides}</Types>')
    sld_ids = "".join(f'<p:sldId id="{255 + i}" r:id="rId{i + 1}"/>' for i in range(1, n + 1))
    presentation = (f'<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n<p:presentation {NS}>'
        f'<p:sldMasterIdLst><p:sldMasterId id="2147483648" r:id="rId1"/></p:sldMasterIdLst>'
        f'<p:sldIdLst>{sld_ids}</p:sldIdLst>'
        '<p:sldSz cx="9144000" cy="6858000"/><p:notesSz cx="6858000" cy="9144000"/></p:presentation>')
    pres_rels = _rels([("rId1", "slideMaster", "slideMasters/slideMaster1.xml")] +
                      [(f"rId{i + 1}", "slide", f"slides/slide{i}.xml") for i in range(1, n + 1)])
    core = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n'
            '<cp:coreProperties xmlns:cp="http://schemas.openxmlformats.org/package/2006/metadata/core-properties" '
            'xmlns:dc="http://purl.org/dc/elements/1.1/">'
            f'<dc:title>{escape(data.get("title", ""))}</dc:title></cp:coreProperties>')
    parts = {
        "[Content_Types].xml": content_types,
        "_rels/.rels": _rels([("rId1", "officeDocument", "ppt/presentation.xml")]),
        "docProps/core.xml": core,
        "ppt/presentation.xml": presentation,
        "ppt/_rels/presentation.xml.rels": pres_rels,
        "ppt/slideMasters/slideMaster1.xml": MASTER,
        "ppt/slideMasters/_rels/slideMaster1.xml.rels": _rels(
            [("rId1", "slideLayout", "../slideLayouts/slideLayout1.xml"), ("rId2", "theme", "../theme/theme1.xml")]),
        "ppt/slideLayouts/slideLayout1.xml": LAYOUT,
        "ppt/slideLayouts/_rels/slideLayout1.xml.rels": _rels(
            [("rId1", "slideMaster", "../slideMasters/slideMaster1.xml")]),
        "ppt/theme/theme1.xml": THEME,
    }
    for i, s in enumerate(slides, 1):
        parts[f"ppt/slides/slide{i}.xml"] = _slide_xml(s.get("title", "").strip(),
                                                        [b.strip() for b in s.get("bullets", [])])
        parts[f"ppt/slides/_rels/slide{i}.xml.rels"] = _rels(
            [("rId1", "slideLayout", "../slideLayouts/slideLayout1.xml")])
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as zf:
        for name in sorted(parts):
            info = zipfile.ZipInfo(name, date_time=(1980, 1, 1, 0, 0, 0))
            info.compress_type = zipfile.ZIP_DEFLATED
            zf.writestr(info, parts[name].encode("utf-8"))
    return buf.getvalue()

def inspect_pptx(data: bytes) -> dict:
    """Kiểm cấu trúc: zip, XML parse được, số slide, text, quan hệ ngoài."""
    try:
        zf = zipfile.ZipFile(io.BytesIO(data))
    except zipfile.BadZipFile as e:
        raise BuildError(f"không phải zip/pptx: {e}") from e
    names = zf.namelist()
    external, texts = [], []
    for name in names:
        raw = zf.read(name)
        if name.endswith((".xml", ".rels")):
            if re.search(rb"<!DOCTYPE|<!ENTITY", raw, re.I):
                raise BuildError(f"{name}: DOCTYPE/ENTITY bị từ chối")
            try:
                root = ET.fromstring(raw)
            except ET.ParseError as e:
                raise BuildError(f"{name}: XML hỏng: {e}") from e
            if name.endswith(".rels"):
                for rel in root:
                    if rel.get("TargetMode") == "External":
                        external.append(rel.get("Target", ""))
            if re.fullmatch(r"ppt/slides/slide\d+\.xml", name):
                texts.append([t.text or "" for t in root.iter(
                    "{http://schemas.openxmlformats.org/drawingml/2006/main}t")])
    return {"parts": names, "slide_count": len(texts), "slide_texts": texts, "external_rels": external}

def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("outline", help="file JSON outline")
    ap.add_argument("-o", "--output", help="file .pptx đầu ra (bỏ trống = chỉ QA)")
    ap.add_argument("--allow-overflow", action="store_true", help="vẫn sinh dù QA error (người duyệt chịu trách nhiệm)")
    a = ap.parse_args(argv)
    p = pathlib.Path(a.outline)
    if not p.is_file() or p.stat().st_size > MAX_INPUT:
        print("outline không tồn tại hoặc vượt trần", file=sys.stderr); return 2
    try:
        data = json.loads(p.read_text(encoding="utf-8"))
        issues = validate_outline(data)
        for i in issues:
            print(f"{i['level'].upper()} slide {i['slide']}: {i['message']}")
        if a.output:
            raw = build_pptx(data, allow_overflow=a.allow_overflow)
            info = inspect_pptx(raw)
            pathlib.Path(a.output).write_bytes(raw)
            print(f"đã ghi {a.output}: {info['slide_count']} slide, {len(raw)} byte, quan hệ ngoài: {info['external_rels']}")
            print("LƯU Ý: chưa render kiểm chứng — mở bằng PowerPoint/LibreOffice thật trước khi dùng.")
        return 1 if any(i["level"] == "error" for i in issues) and not a.allow_overflow else 0
    except (BuildError, json.JSONDecodeError) as e:
        print(f"LỖI: {e}", file=sys.stderr); return 1

if __name__ == "__main__":
    raise SystemExit(main())
