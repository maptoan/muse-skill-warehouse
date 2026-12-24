# Bản khái quát hoá: nen-ngu-canh-ban-giao

Bản public này giữ cơ chế cốt lõi của skill, bỏ tên riêng/hạ tầng/tài khoản/quy tắc riêng, thay ví dụ bằng dữ liệu giả phổ thông. Không thay bản riêng của chủ kho.

- Trigger: nén ngữ cảnh phiên dài hộ chiếu bàn giao tiếp nối phiên
- Điều kiện: 3 lần dùng thật đầu tiên khử nhạy cảm + rà tay, lỗi rollback (trạng thái dùng được=no + gỡ thư mục skill + báo người dùng)
- An toàn: thử dữ liệu giả trước, không đưa secret/dữ liệu thật khi chưa hiểu cổng, hành động gửi/xoá/tiền/credential cần xác nhận.
- Ví dụ giả: dùng file/mẫu tổng hợp nhỏ, kiểm đầu ra bằng tay lần đầu.

## Quy trình cốt lõi
- Nén ngữ cảnh và bàn giao phiên
- Điều kiện bật A2 (20/12/2026)
- Attribution
- Cổng người dùng bắt buộc
- Nguyên tắc nén
- Mục bắt buộc của bản nén/hộ chiếu
- Chấm bản nén theo 6 chiều
- Tạo hộ chiếu
- Tiếp nối từ hộ chiếu
- Không dùng khi
- Giấy phép MIT (toàn văn, hai nguồn)

Đọc SKILL.md kèm thư mục để thi hành; bản này là lớp tổng quát hoá + cổng an toàn cho người dùng chung.
