---
name: media-metadata-privacy
description: Kiểm và gỡ metadata JPEG/PNG (EXIF/GPS/XMP/text) trên bản sao trước khi chia sẻ — duyệt danh sách gỡ trước khi ghi, kiểm lại 0 EXIF/GPS sau gỡ. Stdlib, offline.
---

# Riêng tư metadata ảnh

Kho đích: Chung (bản generic). Clean-room: viết mới từ chức năng trừu tượng, không chép code/biểu đạt gốc. Trạng thái đề xuất A2-SUPERVISED (uses 0/3, 3 lần dùng thật đầu rà tay, lỗi thật thì rollback).

## Cổng an toàn bắt buộc

- `inspect` chỉ đọc. `strip` chỉ ghi khi có `--approve` (người dùng đã duyệt danh sách segment/chunk sẽ gỡ), ghi sang file đích **khác** file gốc, không ghi đè file đích đã tồn tại. Gốc không bao giờ bị sửa.
- Sau ghi, script tự kiểm lại bản sao: còn EXIF/GPS/XMP/text thì báo `ok=false`, exit 1 — không chia sẻ bản đó.
- Không mạng, không credential, không tải ảnh lên dịch vụ gỡ metadata bên ngoài.
- Chỉ JPEG/PNG. Định dạng khác (HEIC/WebP/video) báo rõ không hỗ trợ, không đoán, không đổi đuôi file để lách.

## Quy trình

1. Kiểm: `python3 scripts/media_metadata.py inspect <anh.jpg|anh.png>` → danh sách segment/chunk, cờ `has_exif/has_gps/has_xmp/has_text/risky`, CRC hỏng (PNG).
2. Trình danh sách sẽ gỡ: JPEG gỡ APP1 (EXIF/XMP) + COM, giữ JFIF/ICC/bảng lượng tử/dữ liệu ảnh; PNG gỡ eXIf/tEXt/iTXt/zTXt/tIME, giữ IHDR/PLTE/IDAT/IEND.
3. Duyệt xong mới gỡ: `python3 scripts/media_metadata.py strip <goc> --out <ban-sao> --approve`.
4. Đọc kết quả kiểm lại (`after`): `risky=false, has_exif=false, has_gps=false` mới chia sẻ bản sao. Mở thử bản sao bằng trình xem ảnh để chắc chắn không hỏng hình.

## Giới hạn

- GPS trong PNG nằm trong eXIf nên gỡ eXIf là cắt đường GPS; script không giải mã toạ độ và không in toạ độ.
- Metadata nhúng trong dữ liệu ảnh nén, watermark, hoặc nội dung nhìn thấy trong hình (biển số, giấy tờ) không gỡ được bằng skill này.
- APP0/JFIF và APP2/ICC được giữ; thumbnail nhúng trong JFIF extension (hiếm) không bị gỡ — ảnh nhạy cảm cao nên kiểm segment list và cân nhắc xuất lại ảnh.
- Gỡ APP1 cũng gỡ hồ sơ màu XMP/EXIF orientation: ảnh chụp dọc có thể hiển thị xoay khác nếu trình xem dựa vào orientation — kiểm bằng mắt bước 4.
