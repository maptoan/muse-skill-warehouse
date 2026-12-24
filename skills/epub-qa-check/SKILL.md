---
name: epub-qa-check
description: Kiểm cấu trúc EPUB local — mimetype, container, OPF manifest/spine/metadata, nav/NCX, link và ảnh nội bộ. Cổng EPUBCheck ngoài vẫn bắt buộc trước giao.
---

# Kiểm chất lượng EPUB (cấu trúc local)

Kho đích: Cả 2 (bản generic; bản gắn quy trình xuất bản riêng ở kho riêng). Clean-room: viết mới từ chức năng trừu tượng, không chép code/biểu đạt gốc. Trạng thái đề xuất A2-SUPERVISED (uses 0/3, 3 lần dùng thật đầu rà tay, lỗi thật thì rollback).

## Cổng an toàn bắt buộc

- Chỉ đọc file EPUB được chỉ định; không sửa/ghi đè sách, không mạng, không credential, không tải sách lên dịch vụ kiểm tra bên ngoài.
- **Cổng EPUBCheck ngoài là bắt buộc trước khi giao**: chạy EPUBCheck chính thức trên chính file sẽ giao, chuẩn 0 errors / 0 warnings, ghi rõ file + kết quả thật. Script này là vòng sàng lọc nhanh local, **không thay** EPUBCheck; `ok=true` ở đây không đủ để giao.
- Sách có bản quyền/dữ liệu riêng: kiểm trên máy local, báo cáo chỉ gồm mã lỗi + đường dẫn nội bộ, không trích nội dung chương.

## Quy trình

1. `python3 scripts/epub_qa.py <sach.epub>` (exit 0 đạt cấu trúc, 1 có lỗi).
2. Đọc `issues` theo mã: `mimetype-not-first/compressed/content`, `container-missing/no-rootfile/xml-broken`, `opf-missing/xml-broken`, `metadata-missing-title/language/identifier`, `manifest-file-missing/duplicate-id/no-href/no-media-type`, `spine-empty/unknown-idref`, `toc-missing` (thiếu cả nav EPUB3 lẫn NCX EPUB2), `link-broken`, `image-missing`, `image-not-in-manifest`, `xhtml-xml-broken`, `duplicate-entry`, `not-zip`.
3. Sửa ở nguồn đóng gói (không vá tay trong zip), đóng gói lại, kiểm lại tới 0 issue.
4. Chạy cổng EPUBCheck ngoài trên file cuối; chỉ giao khi EPUBCheck 0/0.

## Giới hạn

- Không kiểm ngữ nghĩa nội dung, thứ tự chương đúng ý tác giả, CSS hiển thị, font nhúng, hay tương thích từng máy đọc.
- Link ngoài (http/mailto/data/#anchor) được bỏ qua, không kiểm sống/chết.
- XHTML kiểm well-formed XML; lỗi HTML5 không well-formed có thể bị gắn cờ dù trình đọc vẫn mở được — đối chiếu EPUBCheck ở cổng ngoài.
