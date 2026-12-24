---
name: presentation-builder
description: Sinh PPTX tối thiểu chỉnh sửa được bằng zip/XML stdlib từ outline JSON, kèm QA tràn chữ heuristic.
---

# presentation-builder

Kho đích dự kiến: Chung. Trạng thái: staging lô 6, A2-SUPERVISED khi vào kho (uses 0/3, 3 lần dùng thật đầu rà tay, lỗi thật thì rollback).

## Mục đích
Biến outline JSON thành file .pptx mở/chỉnh sửa được, chặn slide tràn chữ trước khi sinh.

## Cổng an toàn
- Chỉ đọc file local người dùng chỉ định; không network, không cài đặt, không credential, không thực thi mã/nội dung đầu vào (JS/macro/công thức đều là dữ liệu, bị bỏ/vô hiệu hoá + cảnh báo).
- Dữ liệu giả hoặc đã khử nhạy cảm trước; không đưa secret/dữ liệu khách vào ví dụ, log hay báo cáo. Trần kích thước khai báo trong script, vượt trần bị từ chối.
- Đầu ra là bản chuyển đổi/phát hiện để người duyệt quyết; không tự gửi/đăng/deploy, không tự sửa file nguồn. Ghi file chỉ khi người dùng chỉ định rõ đầu ra.
- Script chỉ dùng Python stdlib, chạy offline.

## Quy trình
1. Viết outline JSON giả/khử nhạy cảm: title + slides[{title,bullets[]}].
2. Chạy QA không -o trước: sửa hết error tràn chữ (tiêu đề >60, bullet >90, tổng >600 ký tự/slide) hoặc ghi lý do dùng --allow-overflow.
3. Sinh PPTX bằng -o, script tự inspect lại (zip/XML/số slide/quan hệ ngoài = 0).
4. Mở file bằng PowerPoint/LibreOffice thật kiểm tràn chữ/render trước khi dùng chính thức — QA ký tự không thay render.

## Chạy script
`python3 scripts/presentation_builder.py examples/outline.json -o /tmp/sample.pptx`

## Giới hạn
Layout cố định tiêu đề+gạch đầu dòng; không ảnh/biểu đồ/animation/hyperlink/notes; QA tràn chữ là heuristic số ký tự; mẫu staging đã mở/chuyển PDF được bằng LibreOffice thật (2 slide, đủ text) nhưng chưa kiểm trên Microsoft PowerPoint. Trần 50 slide, 10 bullet/slide. Text được escape XML, URL chỉ là text.

## Clean-room
Viết mới từ chức năng trừu tượng trong kế hoạch lô 6; không chép biểu đạt/code/hook/script của bản gốc bị loại, không fetch-main/marketplace/installer.

## Kiểm chứng
`python3 -m unittest discover -s tests` và `python3 tests/run_mutations.py` (mutation phải bị test bắt).
