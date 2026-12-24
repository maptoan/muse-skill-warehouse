# dang-nhap-google-web-vi

- Tầng: A2-SUPERVISED
- Nguồn: skill tự viết/adapt, bản đầy đủ kèm thư mục này
- Trigger: dang nhap google web gis
- Dùng khi: Khi nhu cầu khớp trigger_vi và không có skill chính hẹp hơn trong bảng trigger README
- Không dùng khi: Không dùng khi trạng thái dùng được=no, hết hạn, hash lệch, hoặc việc thuộc GAP/skill hẹp hơn
- Điều kiện/giới hạn: 3 lần dùng thật đầu tiên khử nhạy cảm + rà tay, lỗi rollback
- Đầu vào: yêu cầu + dữ liệu người dùng cung cấp cho việc cụ thể.
- Đầu ra: kết quả theo trigger, kèm giới hạn và việc cần xác nhận nếu chạm gửi/xoá/tiền/credential.
- Ví dụ an toàn: thử trước bằng dữ liệu giả/khử nhạy cảm, rà tay đầu ra.
- Hạn rà soát: 2027-03-22
