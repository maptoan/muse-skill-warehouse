#!/usr/bin/env python3
"""Tao 2 DOCX gia toi thieu (chi word/document.xml) de chay thu."""
import pathlib, zipfile
HERE = pathlib.Path(__file__).resolve().parent
def make(name, paras):
    body = "".join(f"<w:p><w:r><w:t>{p}</w:t></w:r></w:p>" for p in paras)
    xml = ('<?xml version="1.0" encoding="UTF-8"?>'
           '<w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">'
           f"<w:body>{body}</w:body></w:document>")
    with zipfile.ZipFile(HERE / name, "w") as z:
        z.writestr("word/document.xml", xml)
make("ban-cu.docx", ["Điều 1. Giá 100 triệu đồng.", "Điều 2. Bên A là Công Ty Gia Lap.",
                     "Điều 3. Bảo mật 2 năm."])
make("ban-moi.docx", ["Điều 1. Giá 120 triệu đồng.", "Điều 2. Bên A là Công Ty Khac Han.",
                      "Điều 4. Phạt 8%."])
print("da tao ban-cu.docx, ban-moi.docx (du lieu gia)")
