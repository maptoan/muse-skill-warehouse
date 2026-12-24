# Bản khái quát hoá: quan-trac-an-toan

Bản public này giữ cơ chế cốt lõi của skill, bỏ tên riêng/hạ tầng/tài khoản/quy tắc riêng, thay ví dụ bằng dữ liệu giả phổ thông. Không thay bản riêng của chủ kho.

- Trigger: thêm rà log metric trace cảnh báo runbook tính năng chạy thật
- Điều kiện: 3 lần dùng thật đầu tiên khử nhạy cảm + rà tay, lỗi rollback (trạng thái dùng được=no + gỡ thư mục skill + báo người dùng)
- An toàn: thử dữ liệu giả trước, không đưa secret/dữ liệu thật khi chưa hiểu cổng, hành động gửi/xoá/tiền/credential cần xác nhận.
- Ví dụ giả: dùng file/mẫu tổng hợp nhỏ, kiểm đầu ra bằng tay lần đầu.

## Quy trình cốt lõi
- Quan trắc và gắn tín hiệu an toàn
- Điều kiện bật A2 (20/12/2026)
- Attribution
- Cổng người dùng bắt buộc
- Bắt đầu từ câu hỏi vận hành
- Log có cấu trúc, không rò rỉ
- Metric và trace
- Cảnh báo và runbook
- Kiểm chứng chính telemetry
- Giấy phép MIT (toàn văn, hai nguồn)

Đọc SKILL.md kèm thư mục để thi hành; bản này là lớp tổng quát hoá + cổng an toàn cho người dùng chung.
