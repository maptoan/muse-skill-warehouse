---
name: anomaly-csv
description: Thống kê robust median/MAD phát hiện spike/dip/drift từ CSV local, offline chỉ-đọc.
kho_dich: Chung
trang_thai: A2-SUPERVISED (uses 0/3)
---

# anomaly-csv

## Cổng an toàn (đọc trước khi dùng)
- CSV local do người dùng khai báo; không tải dữ liệu, không ghi đè file gốc.
- Cột phải là cột số khai báo rõ; ô không phải số bị đếm `skipped_non_numeric`, không tự suy diễn.
- Chỉ dữ liệu local đã khai báo nguồn; không network, không credential, không cài thêm gói.
- Dữ liệu giả/khử nhạy cảm cho 3 lần dùng thật đầu (A2-SUPERVISED, uses 0/3, rà tay từng lần; lỗi thật → rollback: usable=no, gỡ thư mục, báo chủ kho).
- Mọi side-effect (sửa/xóa/gửi/đổi tên/chạy migration/cài gói) cần duyệt riêng ngoài skill này; skill chỉ báo cáo/đề xuất.

## Quy trình
1. Xác nhận file CSV + cột số + ý nghĩa thứ tự dòng (thời gian).
2. Chạy `python3 scripts/anomaly.py <file.csv> <cột>`.
3. Đọc median/MAD, robust z (ngưỡng mặc định 3.5), drift nửa đầu/nửa sau.
4. Đối chiếu từng điểm gắn cờ với nguồn gốc trước khi kết luận; báo cáo kèm n, số ô bỏ qua.

## Giới hạn
- MAD=0 (chuỗi hằng) → điểm khác median gắn cờ z=inf, cần xem tay.
- Drift chỉ so 2 nửa, không bắt mùa vụ/chu kỳ; chuỗi ngắn <4 điểm bị từ chối.
- Không dự báo, không tự sửa/xóa điểm bất thường.
- Kết quả là hỗ trợ rà soát, không thay phán đoán chuyên môn; số liệu thiếu nguồn/ngày phải gắn cờ, không tự điền.
- Clean-room: chỉ lấy chức năng trừu tượng từ kế hoạch build theo lô (24/12/2026); không chép biểu đạt/code/hook/script của bản gốc bị loại, không fetch-main/marketplace/installer.

## Kiểm chứng
Chạy `python3 -m unittest discover -s tests -v` và `python3 tests/mutation_check.py` trong thư mục skill; đạt khi toàn bộ test xanh và mutation bị bắt hết.
