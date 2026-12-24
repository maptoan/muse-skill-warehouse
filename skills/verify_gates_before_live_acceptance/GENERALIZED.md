# Bản khái quát hoá: verify_gates_before_live_acceptance

Bản public này giữ cơ chế cốt lõi của skill, bỏ tên riêng/hạ tầng/tài khoản/quy tắc riêng, thay ví dụ bằng dữ liệu giả phổ thông. Không thay bản riêng của chủ kho.

- Trigger: verify gates before live acceptance
- Điều kiện: Đọc SKILL.md gốc trước khi dùng
- An toàn: thử dữ liệu giả trước, không đưa secret/dữ liệu thật khi chưa hiểu cổng, hành động gửi/xoá/tiền/credential cần xác nhận.
- Ví dụ giả: dùng file/mẫu tổng hợp nhỏ, kiểm đầu ra bằng tay lần đầu.

## Quy trình cốt lõi
- Verify the gate before live acceptance
- List every acceptance criterion and wire it into the gate
- Test the gate with control cases
- Keep the fixer and the gate measuring the same thing
- Measure generation separately from retrieval
- Run blind grading so the passes stay independent
- Feed the measured deficit back to the repair
- Diagnose a batch gate that fails every remaining item
- Probe live on fresh output before you declare a pass
- Available connectors
- Alternatives for better results

Đọc SKILL.md kèm thư mục để thi hành; bản này là lớp tổng quát hoá + cổng an toàn cho người dùng chung.
