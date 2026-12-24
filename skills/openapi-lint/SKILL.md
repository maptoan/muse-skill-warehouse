---
name: openapi-lint
description: Lint OpenAPI 3.x JSON/YAML đơn giản local: operationId, response, path param, $ref, security, cảnh báo endpoint/server nội bộ và chuyển đổi 2.0.
---

# openapi-lint

Kho đích dự kiến: Chung. Trạng thái: staging lô 5, A2-SUPERVISED khi vào kho (uses 0/3, 3 lần dùng thật đầu rà tay, lỗi thật thì rollback).

## Mục đích
Bắt lỗi spec trước khi sinh client/tài liệu và cảnh báo lộ endpoint nội bộ trong bản spec chia sẻ.

## Cổng an toàn
- Chỉ đọc file local người dùng chỉ định; không network, không cài đặt, không thực thi mã/nội dung đầu vào, không sửa file nguồn.
- Dữ liệu giả hoặc đã khử nhạy cảm trước; không đưa secret/dữ liệu khách vào ví dụ, log hay báo cáo. Thấy chuỗi giống secret thì dừng, chỉ báo vị trí đã che.
- Đầu ra là phát hiện/gợi ý để người duyệt quyết; không tự sửa code/spec/trang, không tự gửi/đăng/deploy.
- Script chỉ dùng Python stdlib, chạy offline.

## Quy trình
1. Nhận spec JSON hoặc YAML đơn giản (map/list lồng theo indent); không fetch URL trong spec.
2. Chạy lint, sửa error: version, info, paths, responses 2xx, path param, $ref hỏng, security chưa định nghĩa.
3. Rà warning: http, server/endpoint nội bộ (localhost/IP riêng/.internal//admin), deprecated, thiếu summary/requestBody.
4. Spec swagger 2.0: script chỉ báo điểm chuyển đổi (definitions→components/schemas, consumes/produces→content, host/basePath→servers), không tự ghi đè file.
5. Chạy lại tới khi 0 error; warning giữ lại phải ghi lý do.

## Chạy script
`python3 scripts/openapi_lint.py examples/spec-good.yaml`

## Giới hạn
Parser YAML là tập con tự viết: không anchor/alias, không block scalar |/>, không tab indent, không flow map lồng phức tạp — spec dùng các tính năng đó thì chuyển JSON trước. Không resolve $ref ngoài file, không gọi network.

## Clean-room
Viết mới từ chức năng trừu tượng trong kế hoạch lô 5; không chép biểu đạt/code/hook/script của bản gốc bị loại, không fetch-main/marketplace/installer.

## Kiểm chứng
`python3 -m unittest discover -s tests` và `python3 tests/run_mutations.py` (mutation phải bị test bắt).
