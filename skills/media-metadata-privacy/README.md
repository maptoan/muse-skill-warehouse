# media-metadata-privacy

Kiểm/gỡ metadata JPEG/PNG trên bản sao, duyệt trước ghi, kiểm lại 0 EXIF/GPS.

```bash
python3 scripts/media_metadata.py inspect examples/anh-gia.jpg
python3 scripts/media_metadata.py strip examples/anh-gia.jpg --out /tmp/anh-sach.jpg --approve
python3 -m unittest discover -s tests -v
```

Ảnh ví dụ là file giả dựng bằng script, EXIF chỉ có thẻ GPS rỗng, không toạ độ thật.
