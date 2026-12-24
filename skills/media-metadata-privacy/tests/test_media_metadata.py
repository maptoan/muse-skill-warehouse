import importlib.util, pathlib, struct, unittest, zlib
P = pathlib.Path(__file__).resolve().parents[1] / "scripts" / "media_metadata.py"
spec = importlib.util.spec_from_file_location("media_metadata", P)
m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)

def seg(marker, payload):
    return b"\xff" + bytes([marker]) + struct.pack(">H", len(payload) + 2) + payload

def exif_with_gps():
    # TIFF little-endian, IFD0 có 1 entry tag GPS 0x8825
    tiff = b"II" + struct.pack("<HI", 42, 8)
    tiff += struct.pack("<H", 1)
    tiff += struct.pack("<HHI", 0x8825, 4, 1) + struct.pack("<I", 26)
    tiff += struct.pack("<I", 0)
    return b"Exif\x00\x00" + tiff

def make_jpeg(exif=True, com=True, xmp=False):
    data = b"\xff\xd8" + seg(0xE0, b"JFIF\x00\x01\x01")
    if exif: data += seg(0xE1, exif_with_gps())
    if xmp: data += seg(0xE1, b"http://ns.adobe.com/xap/1.0/\x00<x:xmpmeta/>")
    if com: data += seg(0xFE, b"fake comment GPS here")
    data += seg(0xDB, b"\x00" * 8) + seg(0xC0, b"\x08\x00\x01\x00\x01\x01\x01\x11\x00")
    data += b"\xff\xda" + struct.pack(">H", 8) + b"\x01\x01\x00\x00\x3f\x00" + b"\x11\x22\xff\xd9"
    return data

def chunk(ctype, payload):
    return (struct.pack(">I", len(payload)) + ctype + payload +
            struct.pack(">I", zlib.crc32(ctype + payload) & 0xFFFFFFFF))

def make_png(text=True, exif=True):
    data = b"\x89PNG\r\n\x1a\n"
    data += chunk(b"IHDR", struct.pack(">IIBBBBB", 1, 1, 8, 2, 0, 0, 0))
    if text: data += chunk(b"tEXt", b"Author\x00Fake Person")
    if exif: data += chunk(b"eXIf", exif_with_gps()[6:])
    data += chunk(b"tIME", b"\x07\xe8\x01\x01\x00\x00\x00")
    data += chunk(b"IDAT", zlib.compress(b"\x00\xff\x00\x00"))
    data += chunk(b"IEND", b"")
    return data

class TestJpeg(unittest.TestCase):
    def test_detect_exif(self): self.assertTrue(m.inspect_jpeg(make_jpeg())["has_exif"])
    def test_detect_gps(self): self.assertTrue(m.inspect_jpeg(make_jpeg())["has_gps"])
    def test_detect_xmp(self): self.assertTrue(m.inspect_jpeg(make_jpeg(xmp=True))["has_xmp"])
    def test_clean_jpeg_not_risky(self):
        self.assertFalse(m.inspect_jpeg(make_jpeg(exif=False, com=False))["risky"])
    def test_strip_removes_exif_gps(self):
        cleaned, removed = m.strip_jpeg(make_jpeg(xmp=True))
        info = m.inspect_jpeg(cleaned)
        self.assertFalse(info["has_exif"]); self.assertFalse(info["has_gps"])
        self.assertFalse(info["has_xmp"]); self.assertFalse(info["risky"])
        self.assertGreaterEqual(len(removed), 3)
    def test_strip_keeps_image_data(self):
        cleaned, _ = m.strip_jpeg(make_jpeg())
        self.assertIn(b"\x11\x22", cleaned); self.assertTrue(cleaned.startswith(b"\xff\xd8"))
    def test_strip_keeps_jfif(self):
        cleaned, _ = m.strip_jpeg(make_jpeg())
        self.assertIn(b"JFIF", cleaned)
    def test_not_jpeg_raises(self):
        with self.assertRaises(ValueError): m.inspect_jpeg(b"not jpeg at all")
    def test_truncated_raises(self):
        with self.assertRaises(ValueError): m.inspect_jpeg(b"\xff\xd8\xff\xe1\x00\xff\x00")
    def test_no_gps_when_no_tag(self):
        tiff = b"II" + struct.pack("<HI", 42, 8) + struct.pack("<H", 0) + struct.pack("<I", 0)
        data = b"\xff\xd8" + seg(0xE1, b"Exif\x00\x00" + tiff) + b"\xff\xda\x00\x08\x01\x01\x00\x00\x3f\x00\xff\xd9"
        info = m.inspect_jpeg(data)
        self.assertTrue(info["has_exif"]); self.assertFalse(info["has_gps"])

class TestPng(unittest.TestCase):
    def test_detect_text_exif(self):
        info = m.inspect_png(make_png())
        self.assertTrue(info["has_text"]); self.assertTrue(info["has_exif"]); self.assertTrue(info["has_gps"]); self.assertTrue(info["risky"])
    def test_strip_png_clean(self):
        cleaned, removed = m.strip_png(make_png())
        info = m.inspect_png(cleaned)
        self.assertFalse(info["risky"]); self.assertFalse(info["has_exif"])
        self.assertFalse(info["has_text"]); self.assertIn("eXIf", removed)
    def test_strip_png_keeps_idat_iend(self):
        cleaned, _ = m.strip_png(make_png())
        types = [c["type"] for c in m.inspect_png(cleaned)["chunks"]]
        self.assertIn("IDAT", types); self.assertIn("IEND", types); self.assertIn("IHDR", types)
    def test_bad_crc_detected(self):
        data = bytearray(make_png(text=False, exif=False))
        data[-13] ^= 0xFF
        self.assertTrue(m.inspect_png(bytes(data))["bad_crc"])
    def test_not_png_raises(self):
        with self.assertRaises(ValueError): m.inspect_png(b"\x89PNG wrong")
    def test_clean_png_not_risky(self):
        data = b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB",1,1,8,2,0,0,0)) \
             + chunk(b"IDAT", zlib.compress(b"\x00\x00\x00\x00")) + chunk(b"IEND", b"")
        self.assertFalse(m.inspect_png(data)["risky"])

class TestDispatch(unittest.TestCase):
    def test_unknown_format_raises(self):
        with self.assertRaises(ValueError): m.inspect_bytes(b"GIF89a....")
    def test_strip_bytes_jpeg(self):
        cleaned, _ = m.strip_bytes(make_jpeg())
        self.assertFalse(m.inspect_bytes(cleaned)["risky"])
    def test_strip_bytes_png(self):
        cleaned, _ = m.strip_bytes(make_png())
        self.assertFalse(m.inspect_bytes(cleaned)["risky"])
    def test_original_unchanged(self):
        data = make_jpeg(); m.strip_bytes(data)
        self.assertTrue(m.inspect_bytes(data)["has_gps"])

class TestMutation(unittest.TestCase):
    def _mutant(self, old, new):
        src = P.read_text(); self.assertIn(old, src)
        ns = {}; exec(compile(src.replace(old, new, 1), "mutant", "exec"), ns); return ns
    def test_mut_jpeg_drop_set_killed(self):
        ns = self._mutant("JPEG_DROP = {0xE1, 0xFE}", "JPEG_DROP = {0xFE}")
        cleaned, _ = ns["strip_jpeg"](make_jpeg())
        self.assertTrue(ns["inspect_jpeg"](cleaned)["has_exif"])
    def test_mut_png_drop_set_killed(self):
        ns = self._mutant('b"eXIf", ', "")
        cleaned, _ = ns["strip_png"](make_png())
        self.assertTrue(ns["inspect_png"](cleaned)["has_exif"])
    def test_mut_gps_tag_killed(self):
        ns = self._mutant("tag == 0x8825", "tag == 0x9999")
        self.assertFalse(ns["inspect_jpeg"](make_jpeg())["has_gps"])
        self.assertTrue(m.inspect_jpeg(make_jpeg())["has_gps"])

if __name__ == "__main__":
    unittest.main()
