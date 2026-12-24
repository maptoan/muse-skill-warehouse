#!/usr/bin/env python3
"""So 2 ban DOCX bang zipfile/XML stdlib. Chi doc word/document.xml."""
import difflib, io, json, re, sys, zipfile
import xml.etree.ElementTree as ET
MAX_FILE, MAX_ENTRIES, MAX_XML = 10*1024*1024, 200, 20*1024*1024
W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"

def paragraphs(data: bytes):
    if len(data) > MAX_FILE:
        raise ValueError("file qua tran 10MB")
    try:
        zf = zipfile.ZipFile(io.BytesIO(data))
    except zipfile.BadZipFile:
        raise ValueError("khong phai DOCX/zip hop le")
    infos = zf.infolist()
    if len(infos) > MAX_ENTRIES:
        raise ValueError("qua nhieu entry zip")
    info = next((i for i in infos if i.filename == "word/document.xml"), None)
    if info is None:
        raise ValueError("thieu word/document.xml")
    if info.file_size > MAX_XML:
        raise ValueError("document.xml qua tran giai nen")
    if info.compress_size and info.file_size / max(info.compress_size,1) > 200:
        raise ValueError("ti le nen bat thuong, tu choi")
    raw = zf.read(info)
    if b"<!DOCTYPE" in raw or b"<!ENTITY" in raw:
        raise ValueError("XML chua DOCTYPE/ENTITY, tu choi")
    root = ET.fromstring(raw)
    tracked = {"ins": len(root.findall(f".//{W}ins")), "del": len(root.findall(f".//{W}del"))}
    paras = []
    for p in root.iter(f"{W}p"):
        text = "".join(t.text or "" for t in p.iter(f"{W}t")).strip()
        if text:
            paras.append(text)
    return paras, tracked

def _numbers(s): return re.findall(r"\d+(?:[.,]\d+)*%?", s)
def _names(s):
    words = [w.strip(".,;:()\"\'") for w in s.split()]
    out, run = [], []
    for w in words + [""]:
        if len(w) >= 2 and w[0].isupper() and any(c.islower() for c in w):
            run.append(w)
        else:
            if len(run) >= 2: out.append(" ".join(run))
            run = []
    return out

def compare(old_paras, new_paras):
    sm = difflib.SequenceMatcher(a=old_paras, b=new_paras, autojunk=False)
    added, removed, modified = [], [], []
    for tag, i1, i2, j1, j2 in sm.get_opcodes():
        if tag == "equal":
            continue
        olds, news = old_paras[i1:i2], new_paras[j1:j2]
        pairs = min(len(olds), len(news))
        for k in range(pairs):
            modified.append({"old": olds[k], "new": news[k],
                             "numbers_old": _numbers(olds[k]), "numbers_new": _numbers(news[k]),
                             "names_old": _names(olds[k]), "names_new": _names(news[k])})
        removed.extend(olds[pairs:]); added.extend(news[pairs:])
    return {"added": added, "removed": removed, "modified": modified,
            "counts": {"added": len(added), "removed": len(removed), "modified": len(modified)}}

def compare_files(old_data, new_data):
    op, ot = paragraphs(old_data); np_, nt = paragraphs(new_data)
    r = compare(op, np_)
    r["tracked_changes"] = {"old": ot, "new": nt}
    r["note"] = "Chi liet ke thay doi de nguoi ra quyet; khong tu chap nhan/tu choi sua."
    return r

def main(argv):
    if len(argv) != 3:
        print("usage: docx_compare.py <cu.docx> <moi.docx>", file=sys.stderr); return 2
    try:
        datas = []
        for path in argv[1:]:
            with open(path, "rb") as fh:
                datas.append(fh.read(MAX_FILE + 1))
        print(json.dumps(compare_files(*datas), ensure_ascii=False, indent=2)); return 0
    except Exception as e:
        print(json.dumps({"error": str(e)}, ensure_ascii=False)); return 2

if __name__ == "__main__": raise SystemExit(main(sys.argv))
