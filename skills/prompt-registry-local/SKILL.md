---
name: prompt-registry-local
description: Đăng ký prompt local theo version/hash/diff, append-only, verify toàn vẹn. Không gửi ra ngoài, không lưu secret, không ghi đè version cũ.
---

# Prompt registry local — version/hash/diff

Kho đích: Chung (generic, không chứa quy trình riêng). Trạng thái đề xuất: A2-SUPERVISED (uses 0/3, 3 lần dùng thật đầu rà tay, lỗi thật → rollback).
Clean-room: viết mới hoàn toàn từ chức năng trừu tượng, không chép code/biểu đạt gốc.

## Cổng an toàn bắt buộc

- Chỉ ghi trong `--root` được chỉ định; không mạng, không gửi prompt ra ngoài.
- Quét mẫu giống secret (API key, private key, token) → từ chối lưu, chỉ báo loại mẫu, không in giá trị.
- Append-only: không lệnh delete, không ghi đè version cũ; nội dung trùng hash thì trả version cũ, không tạo version rác.
- Tên prompt regex chặt `[a-z0-9][a-z0-9-_]{0,63}` chống path traversal.
- Prompt chứa dữ liệu khách/bí mật không đăng ký vào bản Chung; chỉ prompt generic/giả.

## Quy trình

1. Thêm: `python3 prompt_registry.py --root ./registry-data add tom-tat --file examples/prompt-v1.txt --message "ban dau"`
2. Liệt kê/xem: `list`, `show tom-tat [--version 1]`.
3. So version: `diff tom-tat 1 2`. Kiểm toàn vẹn: `verify` (hash lại mọi version, báo lệch).
4. Mỗi version ghi sha256 + thời điểm + message trong `meta.json`; trích dẫn prompt bằng `tên@vN` + hash rút gọn khi dùng trong báo cáo.

## Giới hạn

- Không mã hoá khi lưu: root phải là thư mục đã bảo vệ quyền truy cập; secret thật không bao giờ đưa vào prompt đăng ký.
- Diff theo dòng text; prompt nhị phân/ảnh ngoài phạm vi.
