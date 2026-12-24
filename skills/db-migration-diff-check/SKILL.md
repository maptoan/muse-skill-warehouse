---
name: db-migration-diff-check
description: So SQL/schema migration text, cảnh báo DROP/khóa bảng/thiếu rollback; chỉ-đọc, không chạy SQL.
kho_dich: Cả 2
trang_thai: A2-SUPERVISED (uses 0/3)
---

# db-migration-diff-check

## Cổng an toàn (đọc trước khi dùng)
- Chỉ đọc text SQL/schema; KHÔNG kết nối DB, KHÔNG chạy migration, KHÔNG credential.
- DROP/TRUNCATE/DELETE không WHERE = critical/high, phải có rollback + backup kiểm chứng trước khi ai chạy thật (ngoài skill, duyệt riêng).
- Chỉ dữ liệu local đã khai báo nguồn; không network, không credential, không cài thêm gói.
- Dữ liệu giả/khử nhạy cảm cho 3 lần dùng thật đầu (A2-SUPERVISED, uses 0/3, rà tay từng lần; lỗi thật → rollback: usable=no, gỡ thư mục, báo chủ kho).
- Mọi side-effect (sửa/xóa/gửi/đổi tên/chạy migration/cài gói) cần duyệt riêng ngoài skill này; skill chỉ báo cáo/đề xuất.

## Quy trình
1. Nhận file migration (+ file rollback/down nếu có) hoặc 2 bản schema.
2. Chạy `python3 scripts/migcheck.py <migration.sql> [rollback.sql]`.
3. Rà findings theo severity; `NO-ROLLBACK` phải xử lý trước.
4. Đối chiếu khóa bảng theo engine thật (Postgres/MySQL khác nhau) bằng tài liệu engine, không suy từ script.

## Giới hạn
- Regex trên text: SQL sinh động/PLpgSQL phức tạp có thể lọt; không thay review DBA.
- `CONCURRENTLY` là cú pháp Postgres; engine khác bỏ qua cảnh báo này.
- Kết quả là hỗ trợ rà soát, không thay phán đoán chuyên môn; số liệu thiếu nguồn/ngày phải gắn cờ, không tự điền.
- Clean-room: chỉ lấy chức năng trừu tượng từ kế hoạch build theo lô (24/12/2026); không chép biểu đạt/code/hook/script của bản gốc bị loại, không fetch-main/marketplace/installer.

## Kiểm chứng
Chạy `python3 -m unittest discover -s tests -v` và `python3 tests/mutation_check.py` trong thư mục skill; đạt khi toàn bộ test xanh và mutation bị bắt hết.
