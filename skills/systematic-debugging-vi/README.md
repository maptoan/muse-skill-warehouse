# systematic-debugging-vi

- Tầng: A2-SUPERVISED
- Nguồn: skill tự viết/adapt, bản đầy đủ kèm thư mục này
- Trigger: chẩn đoán lỗi test fail hành vi bất thường tìm nguyên nhân gốc
- Dùng khi: Khi nhu cầu khớp trigger_vi và không có skill chính hẹp hơn trong bảng trigger README
- Không dùng khi: Không dùng thay quan-trac-an-toan (thêm tín hiệu), preflight/verify_gates (deploy/nghiệm thu live), mutation_test_restore_verification
- Điều kiện/giới hạn: 3 lần dùng thật đầu tiên khử nhạy cảm + rà tay, lỗi rollback (trạng thái dùng được=no + gỡ thư mục skill + báo người dùng)
- Đầu vào: yêu cầu + dữ liệu người dùng cung cấp cho việc cụ thể.
- Đầu ra: kết quả theo trigger, kèm giới hạn và việc cần xác nhận nếu chạm gửi/xoá/tiền/credential.
- Ví dụ an toàn: thử trước bằng dữ liệu giả/khử nhạy cảm, rà tay đầu ra.
- Hạn rà soát: 2027-03-20
