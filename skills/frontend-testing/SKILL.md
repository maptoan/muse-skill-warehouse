---
name: frontend-testing
description: Chống flaky test frontend: quét tĩnh mầm flaky, phân tích lịch sử chạy, isolation/retry/quarantine. Bổ sung cho frontend-qa-checklist, không lặp click-path/mobile.
---

# frontend-testing

Kho đích dự kiến: Chung. Trạng thái: staging lô 5, A2-SUPERVISED khi vào kho (uses 0/3, 3 lần dùng thật đầu rà tay, lỗi thật thì rollback).

## Mục đích
Giảm test chập chờn che lỗi thật: tìm nguyên nhân flaky, cách ly đúng cách, không tăng retry để giấu.

## Cổng an toàn
- Chỉ đọc file local người dùng chỉ định; không network, không cài đặt, không thực thi mã/nội dung đầu vào, không sửa file nguồn.
- Dữ liệu giả hoặc đã khử nhạy cảm trước; không đưa secret/dữ liệu khách vào ví dụ, log hay báo cáo. Thấy chuỗi giống secret thì dừng, chỉ báo vị trí đã che.
- Đầu ra là phát hiện/gợi ý để người duyệt quyết; không tự sửa code/spec/trang, không tự gửi/đăng/deploy.
- Script chỉ dùng Python stdlib, chạy offline.

## Quy trình
1. Quét tĩnh file test: sleep cố định, .only/.skip, retry>=2, mạng thật, random/đồng hồ không đóng băng, selector giòn, storage/global dùng chung, serial/phụ thuộc thứ tự, thiếu assertion/hook dọn trạng thái.
2. Phân tích lịch sử chạy cùng code (--runs): test vừa pass vừa fail = flaky; fail mọi lượt = lỗi thật; pass nhờ retry tính là flaky.
3. Sửa gốc: chờ điều kiện thay sleep, mock mạng, seed/đóng băng thời gian, selector theo role/label, mỗi test tự dựng + dọn dữ liệu (isolation), chạy xáo thứ tự và song song được.
4. Quarantine test flaky có chủ + hạn gỡ; retry tối đa 1 chỉ để chẩn đoán, ghi sổ lượt pass-nhờ-retry.
5. Chạy lặp bộ mẫu >=3 lần cùng code, 0 flaky mới coi đạt.

## Chạy script
`python3 scripts/flaky_scan.py examples/clean.spec.js && python3 scripts/flaky_scan.py --runs examples/runs.json`

## Giới hạn
Quét tĩnh theo mẫu text: có thể báo giả trong comment/chuỗi, không hiểu ngữ nghĩa framework. Không chạy test, không thực thi JS đầu vào. Lịch sử chạy do người dùng cung cấp dạng JSON.

## Clean-room
Viết mới từ chức năng trừu tượng trong kế hoạch lô 5; không chép biểu đạt/code/hook/script của bản gốc bị loại, không fetch-main/marketplace/installer.

## Kiểm chứng
`python3 -m unittest discover -s tests` và `python3 tests/run_mutations.py` (mutation phải bị test bắt).
