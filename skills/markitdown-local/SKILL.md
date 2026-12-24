---
name: markitdown-local
description: Chuyển text/html/csv/json/docx sang Markdown local có provenance và cảnh báo mất mát, không thực thi JS/macro.
---

# markitdown-local

Kho đích dự kiến: Chung. Trạng thái: staging lô 6, A2-SUPERVISED khi vào kho (uses 0/3, 3 lần dùng thật đầu rà tay, lỗi thật thì rollback).

## Mục đích
Đưa tài liệu đa định dạng về Markdown để đọc/trích dẫn, kèm dấu vết nguồn và danh sách phần bị mất khi chuyển.

## Cổng an toàn
- Chỉ đọc file local người dùng chỉ định; không network, không cài đặt, không credential, không thực thi mã/nội dung đầu vào (JS/macro/công thức đều là dữ liệu, bị bỏ/vô hiệu hoá + cảnh báo).
- Dữ liệu giả hoặc đã khử nhạy cảm trước; không đưa secret/dữ liệu khách vào ví dụ, log hay báo cáo. Trần kích thước khai báo trong script, vượt trần bị từ chối.
- Đầu ra là bản chuyển đổi/phát hiện để người duyệt quyết; không tự gửi/đăng/deploy, không tự sửa file nguồn. Ghi file chỉ khi người dùng chỉ định rõ đầu ra.
- Script chỉ dùng Python stdlib, chạy offline.

## Quy trình
1. Chạy script trên file local; chỉ 5 định dạng text/html/csv/json/docx (zip+XML) bằng stdlib, định dạng khác bị từ chối thay vì đoán.
2. Đọc provenance (tên, format, byte, sha256) và mọi cảnh báo mất mát trước khi dùng bản Markdown; cảnh báo = phần đã bị bỏ (script/macro/ảnh/bảng gộp ô/style), không phải lỗi phụ.
3. Đối chiếu số liệu/trích dẫn quan trọng với file gốc; Markdown chuyển đổi không thay bản gốc làm bằng chứng.

## Chạy script
`python3 scripts/markitdown_local.py examples/sample.html --json`

## Giới hạn
Không PDF/xlsx/pptx/ảnh/OCR; HTML chỉ parse tĩnh (không JS render, không CSS layout); docx mất font/màu/header-footer/footnote; bảng mất gộp ô. Trần 2MB/file, docx giải nén ≤10MB/200 mục, XML có DOCTYPE/ENTITY bị từ chối (XXE).

## Clean-room
Viết mới từ chức năng trừu tượng trong kế hoạch lô 6; không chép biểu đạt/code/hook/script của bản gốc bị loại, không fetch-main/marketplace/installer.

## Kiểm chứng
`python3 -m unittest discover -s tests` và `python3 tests/run_mutations.py` (mutation phải bị test bắt).
