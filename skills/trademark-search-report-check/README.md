# trademark-search-report-check — Kiểm báo cáo tra cứu nhãn hiệu

Thẻ ngắn. Chi tiết + cổng an toàn: `SKILL.md`. Clean-room, A2-SUPERVISED
(3 lần dùng thật đầu rà tay, uses 0/3). Dữ liệu trong `examples/` là dữ liệu giả.

## Chạy
`python3 trademark_check.py examples/bao-cao-mau.json` hoặc `python3 trademark_check.py examples/bao-cao-mau.csv --target-classes 9,42 --target-date 2026-01-15`

## Test
`python3 -m unittest discover -s tests -v` (≥20 ca: lỗi cài sẵn + đối kháng).
Mutation ≥3 logic chính: `python3 tests/mutation_check.py` — sao chép skill sang
thư mục tạm, áp từng đột biến dưới đây, chạy lại test, kỳ vọng test FAIL (bắt được
đột biến); báo `KILLED x/3`. Không sửa file gốc.
1. Bỏ cờ đối chứng sớm hơn chưa gắn cờ → ca tương ứng phải fail.
2. Bỏ kiểm % khớp nhãn kết luận → ca lệch dải phải fail.
3. Bỏ kiểm trùng số đơn → ca trùng phải fail.
