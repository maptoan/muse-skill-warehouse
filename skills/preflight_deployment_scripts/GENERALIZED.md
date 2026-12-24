# Bản khái quát hoá: preflight_deployment_scripts

Bản public này giữ cơ chế cốt lõi của skill, bỏ tên riêng/hạ tầng/tài khoản/quy tắc riêng, thay ví dụ bằng dữ liệu giả phổ thông. Không thay bản riêng của chủ kho.

- Trigger: preflight deployment scripts
- Điều kiện: Đọc SKILL.md gốc trước khi dùng
- An toàn: thử dữ liệu giả trước, không đưa secret/dữ liệu thật khi chưa hiểu cổng, hành động gửi/xoá/tiền/credential cần xác nhận.
- Ví dụ giả: dùng file/mẫu tổng hợp nhỏ, kiểm đầu ra bằng tay lần đầu.

## Quy trình cốt lõi
- Preflight deployment scripts
- Discover the target facts first
- Make the script stop before it can strand the service
- Review the script before its first run
- Keep existing clients working through a rename
- Walk the exact user journey on every variant before handover
- Deliver an openable preview and an independent media fallback
- Exercise the real messaging platform path before handover
- Match sibling commands and live help before handover
- Verify from outside after the run
- Available connectors
- Alternatives for better results

Đọc SKILL.md kèm thư mục để thi hành; bản này là lớp tổng quát hoá + cổng an toàn cho người dùng chung.
