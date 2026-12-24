---
name: api-design
description: Thiết kế và rà soát REST API: resource, status, pagination, định dạng lỗi, versioning, rate-limit, idempotency.
---

# api-design

Kho đích dự kiến: Cả 2. Trạng thái: staging lô 5, A2-SUPERVISED khi vào kho (uses 0/3, 3 lần dùng thật đầu rà tay, lỗi thật thì rollback).

## Mục đích
Chốt thiết kế API trước khi code và rà bản thiết kế JSON bằng script local để bắt lỗi quy ước sớm.

## Cổng an toàn
- Chỉ đọc file local người dùng chỉ định; không network, không cài đặt, không thực thi mã/nội dung đầu vào, không sửa file nguồn.
- Dữ liệu giả hoặc đã khử nhạy cảm trước; không đưa secret/dữ liệu khách vào ví dụ, log hay báo cáo. Thấy chuỗi giống secret thì dừng, chỉ báo vị trí đã che.
- Đầu ra là phát hiện/gợi ý để người duyệt quyết; không tự sửa code/spec/trang, không tự gửi/đăng/deploy.
- Script chỉ dùng Python stdlib, chạy offline.

## Quy trình
1. Xác định resource danh từ số nhiều, quan hệ và singleton nếu có.
2. Chốt versioning (path/header/media-type), auth, rate-limit + header, pagination cursor/offset + trần page size.
3. Mỗi endpoint khai method/path/status thành công/errors[]; POST tạo mới 201, DELETE 200/204, có id thì khai 404.
4. Khai idempotency cho POST/PATCH, error_format thống nhất code/message/request_id.
5. Chạy script trên file thiết kế giả/khử nhạy cảm, sửa hết error, ghi lý do nếu giữ warning.

## Chạy script
`python3 scripts/api_design_check.py examples/design-good.json`

## Giới hạn
Script kiểm quy ước trên bản thiết kế JSON tự khai, không kiểm API đang chạy, không thay review nghiệp vụ/bảo mật. Tên resource bất quy tắc (news, data) có thể báo PLURAL giả — khai singleton hoặc ghi lý do.

## Clean-room
Viết mới từ chức năng trừu tượng trong kế hoạch lô 5; không chép biểu đạt/code/hook/script của bản gốc bị loại, không fetch-main/marketplace/installer.

## Kiểm chứng
`python3 -m unittest discover -s tests` và `python3 tests/run_mutations.py` (mutation phải bị test bắt).
