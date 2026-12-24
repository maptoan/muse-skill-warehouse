# Bản khái quát hoá: dang-nhap-google-web-vi

Bản public này giữ cơ chế cốt lõi của skill, bỏ tên riêng/hạ tầng/tài khoản/quy tắc riêng, thay ví dụ bằng dữ liệu giả phổ thông. Không thay bản riêng của chủ kho.

- Trigger: dang nhap google web gis
- Điều kiện: 3 lần dùng thật đầu tiên khử nhạy cảm + rà tay, lỗi rollback
- An toàn: thử dữ liệu giả trước, không đưa secret/dữ liệu thật khi chưa hiểu cổng, hành động gửi/xoá/tiền/credential cần xác nhận.
- Ví dụ giả: dùng file/mẫu tổng hợp nhỏ, kiểm đầu ra bằng tay lần đầu.

## Quy trình cốt lõi
- Đăng nhập Google trên web bằng GIS (bản adapt thử)
- Ranh giới cứng
- Kiến trúc ưu tiên
- Verify ID token ở backend (thiếu một mục = chưa đạt)
- Frontend GIS + header
- Checklist rà trước khi giao (trial kiểm được)

Đọc SKILL.md kèm thư mục để thi hành; bản này là lớp tổng quát hoá + cổng an toàn cho người dùng chung.
