---
name: call-summary
description: Transcript cuộc gọi thành tóm tắt, quyết định, việc tiếp theo và nháp email — duyệt trước khi gửi, không tự gửi.
---

# call-summary

Kho đích dự kiến: Chung. Trạng thái: staging lô 8, A2-SUPERVISED khi vào kho (uses 0/3, 3 lần dùng thật đầu rà tay, lỗi thật thì rollback).

## Mục đích
Trích quyết định/việc/câu hỏi mở từ transcript, mỗi ý kèm số dòng gốc; soạn nháp email gắn nhãn CHƯA GỬI.

## Cổng an toàn
- Chỉ đọc file local người dùng chỉ định; không network, không cài đặt, không thực thi mã/nội dung đầu vào, không sửa file nguồn.
- Dữ liệu giả hoặc đã khử nhạy cảm trước; không đưa secret/dữ liệu khách vào ví dụ, log hay báo cáo (mẫu giả dùng FAKE).
- Transcript chứa dữ liệu nhạy cảm thì khử trước; dòng giống secret bị loại khỏi đầu ra và gắn cảnh báo.
- KHÔNG gửi email/tin nhắn dưới mọi hình thức; nháp chỉ để người duyệt nguyên văn rồi tự gửi bằng kênh của họ.
- Không bịa quyết định, chủ việc hay hạn: transcript không nêu thì ghi «chưa rõ/chưa nêu».
- Script chỉ dùng Python stdlib, chạy offline.

## Quy trình
1. Nhận transcript dạng `Tên: nội dung` mỗi dòng (có thể kèm `[hh:mm]`).
2. Chạy script, đối chiếu từng ý với số dòng gốc.
3. Người duyệt sửa nháp, xác nhận chủ/hạn còn thiếu với người tham dự trước khi gửi.

## Chạy script
`python3 scripts/call_summary.py examples/transcript-gia.txt`

## Giới hạn
Nhận diện theo từ khóa (quyết định/chốt/thống nhất; sẽ/cần/phụ trách...) nên có thể sót ý diễn đạt khác hoặc bắt nhầm câu giả định — rà tay trước khi dùng. Không tóm tắt trừu tượng, chỉ trích nguyên văn.

## Clean-room
Viết mới từ chức năng trừu tượng trong kế hoạch lô 8; không chép biểu đạt/code/hook/script của bản gốc bị loại, không fetch-main/marketplace/installer.

## Kiểm chứng
`python3 -m unittest discover -s tests` và `python3 tests/run_mutations.py` (mutation phải bị test bắt).
