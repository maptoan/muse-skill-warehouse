#!/usr/bin/env python3
"""Kiểm/gỡ metadata JPEG/PNG bằng stdlib trên BẢN SAO.
inspect: chỉ đọc. strip: cần --approve, ghi file đích khác file nguồn,
kiểm lại sau ghi (0 EXIF/GPS/text). Không mạng, không ghi đè gốc."""
import argparse, json, os, struct, sys, zlib

JPEG_DROP = {0xE1, 0xFE}          # APP1 (EXIF/XMP), COM
PNG_DROP = {b"eXIf", b"tEXt", b"iTXt", b"zTXt", b"tIME"}
PNG_KEEP_CRITICAL = {b"IHDR", b"PLTE", b"IDAT", b"IEND", b"tRNS"}


def _tiff_has_gps(data):
    """data = TIFF payload sau 'Exif\\0\\0'. Tìm GPS IFD pointer 0x8825."""
    try:
        if len(data) < 8:
            return False
        endian = "<" if data[:2] == b"II" else ">" if data[:2] == b"MM" else None
        if not endian:
            return False
        magic, ifd_off = struct.unpack(endian + "HI", data[2:8])
        if magic != 42:
            return False
        seen = 0
        while ifd_off and seen < 8:
            if ifd_off + 2 > len(data):
                return False
            (n,) = struct.unpack(endian + "H", data[ifd_off:ifd_off + 2])
            for i in range(n):
                off = ifd_off + 2 + i * 12
                if off + 12 > len(data):
                    return False
                (tag,) = struct.unpack(endian + "H", data[off:off + 2])
                if tag == 0x8825:
                    return True
            nxt = ifd_off + 2 + n * 12
            if nxt + 4 > len(data):
                return False
            (ifd_off,) = struct.unpack(endian + "I", data[nxt:nxt + 4])
            seen += 1
    except struct.error:
        return False
    return False


def inspect_jpeg(data):
    if not data.startswith(b"\xff\xd8"):
        raise ValueError("không phải JPEG (thiếu SOI)")
    segs, i, has_exif, has_gps, has_xmp = [], 2, False, False, False
    while i + 4 <= len(data):
        if data[i] != 0xFF:
            raise ValueError(f"segment hỏng tại offset {i}")
        marker = data[i + 1]
        if marker == 0xDA:                      # SOS: phần ảnh nén, dừng duyệt
            segs.append({"marker": "SOS", "offset": i})
            break
        if marker == 0xD9:
            segs.append({"marker": "EOI", "offset": i}); break
        (length,) = struct.unpack(">H", data[i + 2:i + 4])
        if length < 2 or i + 2 + length > len(data):
            raise ValueError(f"độ dài segment hỏng tại offset {i}")
        payload = data[i + 4:i + 2 + length]
        name = {0xE0: "APP0/JFIF", 0xE1: "APP1", 0xE2: "APP2/ICC",
                0xFE: "COM", 0xDB: "DQT", 0xC0: "SOF0", 0xC4: "DHT"}.get(
                    marker, f"FF{marker:02X}")
        if marker == 0xE1 and payload.startswith(b"Exif\x00\x00"):
            has_exif = True
            has_gps = has_gps or _tiff_has_gps(payload[6:])
            name = "APP1/EXIF"
        if marker == 0xE1 and b"xmp" in payload[:64].lower():
            has_xmp = True; name = "APP1/XMP"
        segs.append({"marker": name, "offset": i, "bytes": length + 2})
        i += 2 + length
    return {"format": "jpeg", "segments": segs, "has_exif": has_exif,
            "has_gps": has_gps, "has_xmp": has_xmp,
            "risky": has_exif or has_gps or has_xmp or
                     any(s["marker"] == "COM" for s in segs)}


def strip_jpeg(data):
    inspect_jpeg(data)
    out, i = bytearray(b"\xff\xd8"), 2
    removed = []
    while i + 4 <= len(data):
        marker = data[i + 1]
        if marker == 0xDA:
            out += data[i:]; return bytes(out), removed
        (length,) = struct.unpack(">H", data[i + 2:i + 4])
        seg = data[i:i + 2 + length]
        if marker in JPEG_DROP:
            removed.append(f"FF{marker:02X}")
        else:
            out += seg
        i += 2 + length
        if marker == 0xD9:
            break
    return bytes(out), removed


def inspect_png(data):
    if not data.startswith(b"\x89PNG\r\n\x1a\n"):
        raise ValueError("không phải PNG (chữ ký sai)")
    chunks, i, bad_crc, png_gps = [], 8, [], False
    while i + 8 <= len(data):
        (length,) = struct.unpack(">I", data[i:i + 4])
        ctype = data[i + 4:i + 8]
        if i + 12 + length > len(data):
            raise ValueError(f"chunk {ctype!r} vượt file")
        payload = data[i + 8:i + 8 + length]
        (crc,) = struct.unpack(">I", data[i + 8 + length:i + 12 + length])
        if zlib.crc32(ctype + payload) & 0xFFFFFFFF != crc:
            bad_crc.append(ctype.decode("latin1"))
        if ctype == b"eXIf":
            png_gps = png_gps or _tiff_has_gps(payload)
        chunks.append({"type": ctype.decode("latin1"), "bytes": length})
        i += 12 + length
        if ctype == b"IEND":
            break
    types = [c["type"] for c in chunks]
    return {"format": "png", "chunks": chunks, "bad_crc": bad_crc,
            "has_exif": "eXIf" in types,
            "has_gps": png_gps,
            "has_text": any(t in types for t in ("tEXt", "iTXt", "zTXt")),
            "risky": any(t.encode() in PNG_DROP for t in types)}


def strip_png(data):
    inspect_png(data)
    out, i, removed = bytearray(data[:8]), 8, []
    while i + 8 <= len(data):
        (length,) = struct.unpack(">I", data[i:i + 4])
        ctype = data[i + 4:i + 8]
        chunk = data[i:i + 12 + length]
        if ctype in PNG_DROP:
            removed.append(ctype.decode("latin1"))
        else:
            out += chunk
        i += 12 + length
        if ctype == b"IEND":
            break
    return bytes(out), removed


def inspect_bytes(data):
    if data.startswith(b"\xff\xd8"):
        return inspect_jpeg(data)
    if data.startswith(b"\x89PNG"):
        return inspect_png(data)
    raise ValueError("chỉ hỗ trợ JPEG/PNG; định dạng khác báo rõ, không đoán")


def strip_bytes(data):
    if data.startswith(b"\xff\xd8"):
        return strip_jpeg(data)
    if data.startswith(b"\x89PNG"):
        return strip_png(data)
    raise ValueError("chỉ hỗ trợ JPEG/PNG")


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("cmd", choices=["inspect", "strip"])
    ap.add_argument("src")
    ap.add_argument("--out")
    ap.add_argument("--approve", action="store_true",
                    help="người dùng đã duyệt danh sách segment/chunk sẽ gỡ")
    a = ap.parse_args(argv)
    with open(a.src, "rb") as f:
        data = f.read()
    try:
        info = inspect_bytes(data)
    except ValueError as e:
        print(json.dumps({"ok": False, "error": str(e)}, ensure_ascii=False)); return 2
    if a.cmd == "inspect":
        print(json.dumps({"ok": True, **info}, ensure_ascii=False, indent=2)); return 0
    if not a.approve:
        print(json.dumps({"ok": False, "error": "thiếu --approve: duyệt danh sách gỡ trước khi ghi",
                          **info}, ensure_ascii=False, indent=2)); return 1
    if not a.out:
        print(json.dumps({"ok": False, "error": "thiếu --out"}, ensure_ascii=False)); return 2
    if os.path.abspath(a.out) == os.path.abspath(a.src):
        print(json.dumps({"ok": False, "error": "cấm ghi đè file gốc"}, ensure_ascii=False))
        return 1
    if os.path.exists(a.out):
        print(json.dumps({"ok": False, "error": "file đích đã tồn tại, không ghi đè"},
                         ensure_ascii=False)); return 1
    cleaned, removed = strip_bytes(data)
    with open(a.out, "xb") as f:
        f.write(cleaned)
    after = inspect_bytes(cleaned)
    clean = not after["risky"] and not after["has_exif"] and not after["has_gps"]
    print(json.dumps({"ok": clean, "removed": removed, "out": a.out,
                      "before": info, "after": after}, ensure_ascii=False, indent=2))
    return 0 if clean else 1


if __name__ == "__main__":
    sys.exit(main())
