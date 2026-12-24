---
name: ship-learn-next
description: Kế hoạch thực hành đo được: sản phẩm nhỏ, việc hằng ngày có metric/mục tiêu/bằng chứng, vòng phản hồi theo giai đoạn.
---

# ship-learn-next

Kho đích dự kiến: Chung. Trạng thái: staging lô 8, A2-SUPERVISED khi vào kho (uses 0/3, 3 lần dùng thật đầu rà tay, lỗi thật thì rollback).

## Mục đích
Biến mục tiêu học thành lịch thực hành 4 giai đoạn (nền tảng → tự làm → mở rộng → chia sẻ), mỗi ngày có việc đo được.

## Cổng an toàn
- Chỉ đọc file local người dùng chỉ định; không network, không cài đặt, không thực thi mã/nội dung đầu vào, không sửa file nguồn.
- Dữ liệu giả hoặc đã khử nhạy cảm trước; không đưa secret/dữ liệu khách vào ví dụ, log hay báo cáo (mẫu giả dùng FAKE).
- Mục tiêu mơ hồ («giỏi hơn») không có sản phẩm đo được thì bị gắn cờ; phải khai sản phẩm nhỏ cụ thể.
- Không bịa thành tích/tiến độ: checkpoint chỉ đếm bằng chứng thật người học nộp.
- Kế hoạch là gợi ý nhịp học, không cam kết kết quả; điều chỉnh phút/ngày theo sức thật.
- Script chỉ dùng Python stdlib, chạy offline.

## Quy trình
1. Khai JSON: goal, product, minutes_per_day, days.
2. Chạy script nhận lịch từng ngày + checkpoint cuối giai đoạn.
3. Cuối giai đoạn đo metric: chưa đạt thì lặp lại giai đoạn, đạt mới tiến — quyết bằng số, không bằng cảm giác.

## Chạy script
`python3 scripts/ship_learn_next.py examples/ke-hoach-gia.json`

## Giới hạn
Khung 4 giai đoạn cố định, việc hằng ngày là mẫu chung theo sản phẩm khai báo; người học tự cụ thể hóa bài tập từng ngày.

## Clean-room
Viết mới từ chức năng trừu tượng trong kế hoạch lô 8; không chép biểu đạt/code/hook/script của bản gốc bị loại, không fetch-main/marketplace/installer.

## Kiểm chứng
`python3 -m unittest discover -s tests` và `python3 tests/run_mutations.py` (mutation phải bị test bắt).
