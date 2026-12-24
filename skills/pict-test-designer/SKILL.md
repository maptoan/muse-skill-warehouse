---
name: pict-test-designer
description: Thiết kế ca test pairwise (2-way covering array) từ tham số/giá trị/ràng buộc cấm tổ hợp, xác định, kiểm phủ bằng brute-force.
---

# pict-test-designer

Kho đích dự kiến: Chung. Trạng thái: staging lô 5, A2-SUPERVISED khi vào kho (uses 0/3, 3 lần dùng thật đầu rà tay, lỗi thật thì rollback).

## Mục đích
Phủ mọi cặp giá trị tham số bằng ít ca hơn tích Descartes, tôn trọng tổ hợp cấm và ca hạt giống bắt buộc.

## Cổng an toàn
- Chỉ đọc file local người dùng chỉ định; không network, không cài đặt, không thực thi mã/nội dung đầu vào, không sửa file nguồn.
- Dữ liệu giả hoặc đã khử nhạy cảm trước; không đưa secret/dữ liệu khách vào ví dụ, log hay báo cáo. Thấy chuỗi giống secret thì dừng, chỉ báo vị trí đã che.
- Đầu ra là phát hiện/gợi ý để người duyệt quyết; không tự sửa code/spec/trang, không tự gửi/đăng/deploy.
- Script chỉ dùng Python stdlib, chạy offline.

## Quy trình
1. Liệt kê tham số + giá trị đại diện (gộp giá trị tương đương trước), khai constraints cấm tổ hợp không khả thi/nguy hiểm.
2. Khai seed_cases cho ca bắt buộc (đường chính, biên quan trọng).
3. Chạy sinh ca; đọc coverage: cặp khả thi phủ 100%, cặp bị cấm không tính.
4. Rà tay: pairwise không phủ tương tác 3 chiều — thêm ca riêng cho tổ hợp rủi ro cao đã biết.
5. Gắn mỗi ca với kỳ vọng kết quả trước khi chạy test thật.

## Chạy script
`python3 scripts/pairwise.py examples/model.json`

## Giới hạn
Greedy cho bộ ca gần tối thiểu, không cam kết tối thiểu tuyệt đối. Không gian rất lớn dùng heuristic điền dần (vẫn kiểm phủ cặp khả thi theo cặp trực tiếp). Giá trị phải JSON-serializable để so sánh.

## Clean-room
Viết mới từ chức năng trừu tượng trong kế hoạch lô 5; không chép biểu đạt/code/hook/script của bản gốc bị loại, không fetch-main/marketplace/installer.

## Kiểm chứng
`python3 -m unittest discover -s tests` và `python3 tests/run_mutations.py` (mutation phải bị test bắt).
