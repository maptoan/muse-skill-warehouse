#!/usr/bin/env python3
"""Kiểm cấu trúc EPUB local (stdlib): mimetype, container, OPF manifest/spine,
NCX/nav, link nội bộ, ảnh. KHÔNG thay EPUBCheck — cổng ngoài ghi trong SKILL.md."""
import argparse, json, posixpath, re, sys, zipfile
import xml.etree.ElementTree as ET
from urllib.parse import unquote, urlsplit

NS = {"c": "urn:oasis:names:tc:opendocument:xmlns:container",
      "opf": "http://www.idpf.org/2007/opf",
      "dc": "http://purl.org/dc/elements/1.1/"}


def _local(tag):
    return tag.rsplit("}", 1)[-1]


def _resolve(base_dir, href):
    href = unquote(urlsplit(href).path)
    if not href:
        return None
    return posixpath.normpath(posixpath.join(base_dir, href))


def check_epub(path):
    issues = []          # {code, detail}
    def add(code, detail):
        issues.append({"code": code, "detail": detail})
    try:
        zf = zipfile.ZipFile(path)
    except (zipfile.BadZipFile, OSError) as e:
        return {"ok": False, "issues": [{"code": "not-zip", "detail": str(e)}]}
    names = zf.namelist()
    nameset = set(names)
    if len(names) != len(nameset):
        add("duplicate-entry", "zip có entry trùng tên")
    if any(n.startswith("/") or ".." in n.split("/") for n in names):
        add("entry-path-traversal", "entry zip có đường dẫn thoát thư mục")
    if sum(zf.getinfo(n).file_size for n in names) > 500_000_000:
        add("zip-too-large", "tổng dung lượng giải nén >500MB, dừng kiểm nội dung")
        return {"ok": False, "issues": issues, "manifest_items": 0, "spine_items": 0,
                "metadata": {}, "note": "Dừng sớm vì kích thước."}
    if not names or names[0] != "mimetype":
        add("mimetype-not-first", "mimetype phải là entry đầu tiên")
    else:
        info = zf.getinfo("mimetype")
        if info.compress_type != zipfile.ZIP_STORED:
            add("mimetype-compressed", "mimetype phải lưu không nén (stored)")
        if zf.read("mimetype").strip() != b"application/epub+zip":
            add("mimetype-content", "nội dung mimetype sai")
    # container.xml -> OPF
    opf_path = None
    if "META-INF/container.xml" not in nameset:
        add("container-missing", "thiếu META-INF/container.xml")
    else:
        try:
            root = ET.fromstring(zf.read("META-INF/container.xml"))
            for el in root.iter():
                if _local(el.tag) == "rootfile" and el.get("full-path"):
                    opf_path = el.get("full-path"); break
            if not opf_path:
                add("container-no-rootfile", "container.xml không chỉ rootfile")
        except ET.ParseError as e:
            add("container-xml-broken", str(e))
    if opf_path and opf_path not in nameset:
        add("opf-missing", f"OPF {opf_path} không có trong zip"); opf_path = None
    manifest, spine, metadata = {}, [], {}
    if opf_path:
        opf_dir = posixpath.dirname(opf_path)
        try:
            root = ET.fromstring(zf.read(opf_path))
        except ET.ParseError as e:
            add("opf-xml-broken", str(e)); root = None
        if root is not None:
            for el in root.iter():
                tag = _local(el.tag)
                if tag == "item" and el.get("id"):
                    if el.get("id") in manifest:
                        add("manifest-duplicate-id", el.get("id"))
                    manifest[el.get("id")] = {
                        "href": el.get("href", ""),
                        "media-type": el.get("media-type", ""),
                        "properties": el.get("properties", ""),
                        "path": _resolve(opf_dir, el.get("href", ""))}
                elif tag == "itemref" and el.get("idref"):
                    spine.append(el.get("idref"))
                elif tag in ("title", "language", "identifier") and el.text:
                    metadata[tag] = el.text.strip()
            for req in ("title", "language", "identifier"):
                if req not in metadata:
                    add(f"metadata-missing-{req}", f"thiếu dc:{req}")
            for iid, item in manifest.items():
                if not item["href"]:
                    add("manifest-no-href", iid)
                elif item["path"] not in nameset:
                    add("manifest-file-missing", f"{iid}: {item['path']}")
                if not item["media-type"]:
                    add("manifest-no-media-type", iid)
            if not spine:
                add("spine-empty", "spine rỗng")
            for ref in spine:
                if ref not in manifest:
                    add("spine-unknown-idref", ref)
            has_nav = any("nav" in i["properties"].split() for i in manifest.values())
            has_ncx = any(i["media-type"] == "application/x-dtbncx+xml"
                          for i in manifest.values())
            if not has_nav and not has_ncx:
                add("toc-missing", "không có nav (EPUB3) lẫn NCX (EPUB2)")
            # Link/ảnh nội bộ trong XHTML + NCX
            for iid, item in manifest.items():
                p = item["path"]
                if p not in nameset:
                    continue
                if item["media-type"] not in ("application/xhtml+xml",
                                              "application/x-dtbncx+xml", "text/html"):
                    continue
                text = zf.read(p).decode("utf-8", "replace")
                base = posixpath.dirname(p)
                for href in re.findall(r'(?:href|src)\s*=\s*"([^"]+)"', text):
                    if re.match(r"^(https?:|mailto:|data:|#)", href):
                        continue
                    target = _resolve(base, href)
                    if target and target not in nameset:
                        kind = "image-missing" if re.search(
                            r"\.(png|jpe?g|gif|svg|webp)$", target, re.I) else "link-broken"
                        add(kind, f"{p} -> {href}")
                if item["media-type"] == "application/xhtml+xml":
                    try:
                        ET.fromstring(zf.read(p))
                    except ET.ParseError as e:
                        add("xhtml-xml-broken", f"{p}: {e}")
            # Ảnh trong zip nhưng không khai manifest (orphan, cảnh báo nhẹ)
            declared = {i["path"] for i in manifest.values()}
            for n in names:
                if re.search(r"\.(png|jpe?g|gif|webp)$", n, re.I) and n not in declared:
                    add("image-not-in-manifest", n)
    return {"ok": not issues, "issues": issues,
            "manifest_items": len(manifest), "spine_items": len(spine),
            "metadata": metadata,
            "note": "Kiểm cấu trúc local; cổng EPUBCheck ngoài vẫn bắt buộc trước giao."}


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("epub")
    a = ap.parse_args(argv)
    r = check_epub(a.epub)
    print(json.dumps(r, ensure_ascii=False, indent=2))
    return 0 if r["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
