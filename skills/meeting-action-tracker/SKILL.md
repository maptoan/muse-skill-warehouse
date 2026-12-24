---
name: meeting-action-tracker
description: Trích việc, chủ việc và hạn từ biên bản họp; cảnh báo trễ/sắp hạn theo ngày khai tường minh, không bịa hạn.
---

# meeting-action-tracker

Kho đích dự kiến: Cả 2 (bản generic; bản gắn quy trình riêng để kho riêng). Trạng thái: staging lô 8, A2-SUPERVISED khi vào kho (uses 0/3, 3 lần dùng thật đầu rà tay, lỗi thật thì rollback).

## Mục đích
Biến biên bản thành danh sách việc có chủ/hạn/trạng thái để theo dõi tới khi xong.

## Cổng an toàn
- Chỉ đọc file local người dùng chỉ định; không network, không cài đặt, không thực thi mã/nội dung đầu vào, không sửa file nguồn.
- Dữ liệu giả hoặc đã khử nhạy cảm trước; không đưa secret/dữ liệu khách vào ví dụ, log hay báo cáo (mẫu giả dùng FAKE).
- Ngày đối chiếu phải khai tường minh bằng `--today`; script không tự lấy ngày hệ thống để kết quả tái lập được.
- Thiếu chủ/hạn thì để trống + cờ THIEU_CHU/THIEU_HAN, tuyệt đối không suy đoán hay bịa hạn.
- Biên bản chứa dữ liệu khách/bí mật thì khử trước; dòng giống secret bị loại và gắn cảnh báo.
- Script chỉ dùng Python stdlib, chạy offline.

## Quy trình
1. Biên bản dùng dòng `- [ ] Việc (chủ: Tên, hạn: dd/mm/yyyy)` hoặc câu `Tên sẽ ... trước dd/mm/yyyy`.
2. Chạy script với `--today` là ngày rà soát.
3. Xử lý việc TRE_HAN/SAP_HAN và bổ sung chủ/hạn còn thiếu bằng xác nhận thật, không tự điền.

## Chạy script
`python3 scripts/meeting_actions.py examples/bien-ban-gia.md --today 2026-12-24`

## Giới hạn
Chỉ nhận hai mẫu dòng trên; việc diễn đạt tự do khác mẫu sẽ bị bỏ qua (thà sót còn hơn bịa). Hạn tương đối («tuần sau») không tự quy đổi.

## Clean-room
Viết mới từ chức năng trừu tượng trong kế hoạch lô 8; không chép biểu đạt/code/hook/script của bản gốc bị loại, không fetch-main/marketplace/installer.

## Kiểm chứng
`python3 -m unittest discover -s tests` và `python3 tests/run_mutations.py` (mutation phải bị test bắt).
