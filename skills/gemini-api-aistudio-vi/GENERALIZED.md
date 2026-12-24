# Bản khái quát hoá: gemini-api-aistudio-vi

Bản public này giữ cơ chế cốt lõi của skill, bỏ tên riêng/hạ tầng/tài khoản/quy tắc riêng, thay ví dụ bằng dữ liệu giả phổ thông. Không thay bản riêng của chủ kho.

- Trigger: gemini api aistudio
- Điều kiện: 3 lần dùng thật đầu tiên khử nhạy cảm + rà tay, lỗi rollback
- An toàn: thử dữ liệu giả trước, không đưa secret/dữ liệu thật khi chưa hiểu cổng, hành động gửi/xoá/tiền/credential cần xác nhận.
- Ví dụ giả: dùng file/mẫu tổng hợp nhỏ, kiểm đầu ra bằng tay lần đầu.

## Quy trình cốt lõi
- Gemini API qua AI Studio (bản adapt thử)
- Đường mặc định duy nhất
- Luật key của người dùng (bắt buộc)
- Mẫu dùng giữ lại từ bản gốc
- Checklist rà trước khi giao (trial kiểm được)

Đọc SKILL.md kèm thư mục để thi hành; bản này là lớp tổng quát hoá + cổng an toàn cho người dùng chung.
