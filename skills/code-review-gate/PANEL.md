# Panel rà soát nội bộ 2 vòng — code-review-gate

## Vòng 1

Vai rủi ro:
- Báo cáo chép lại dòng chứa bí mật là tự làm lộ thêm. Đã sửa: chỉ nêu file + loại, test khẳng định giá trị không xuất hiện.
- Bằng chứng test là tự khai, dễ làm giả. Đã sửa: ghi rõ "tự khai, không tự chạy test"; thiếu/không số/0 đạt thì tối đa ĐẠT CÓ ĐIỀU KIỆN.
- Câu ra lệnh ẩn trong diff có thể lái kết luận. Đã sửa: diff là dữ liệu, có test đối kháng; số test trong diff không tính.
- ADR tự ghi đè bản ghi cũ. Đã sửa: chỉ ghi file mới khi được yêu cầu và có dấu hiệu kiến trúc.

Vai gợi ý tối ưu:
- Mã thoát riêng cho từng kết luận và `--json` để máy khác đọc được. Đã nhận.
- Gợi ý ADR chỉ khi có dấu hiệu thật (phụ thuộc/migration/API/hạ tầng), tránh sinh giấy tờ thừa. Đã nhận, có test không gợi ý thừa.

## Vòng 2 (phân xử + kiểm chứng)

- Bác đề xuất tự sửa diff/tự hợp nhất: ngoài phạm vi, rủi ro cao hơn lợi ích.
- Trial dữ liệu giả: diff sạch + 12 test đạt = ĐẠT (thoát 0); diff rủi ro + test hỏng = CHẶN (thoát 1).
- Mutation vòng đầu: 5/6 bị bắt; M5 (ghi đè) sống sót vì chặn hai lớp mà mutation chỉ gỡ một lớp. Đã đổi mutation chạm lớp quyết định, chạy lại 6/6 bị bắt, hoàn nguyên so SHA-256.
- Kết luận: ĐẠT để dùng có giám sát; giới hạn mẫu dấu hiệu đã ghi trong README.
