# docx-redline-compare — So hai bản DOCX

Thẻ ngắn. Chi tiết + cổng an toàn: `SKILL.md`. Clean-room, A2-SUPERVISED
(3 lần dùng thật đầu rà tay, uses 0/3). Dữ liệu trong `examples/` là dữ liệu giả.

## Chạy
`python3 docx_compare.py examples/ban-cu.docx examples/ban-moi.docx` (file giả tạo bằng `examples/tao-vi-du.py`)

## Test
`python3 -m unittest discover -s tests -v` (≥20 ca: lỗi cài sẵn + đối kháng).
Mutation ≥3 logic chính: `python3 tests/mutation_check.py` — sao chép skill sang
thư mục tạm, áp từng đột biến dưới đây, chạy lại test, kỳ vọng test FAIL (bắt được
đột biến); báo `KILLED x/3`. Không sửa file gốc.
1. Bỏ tách thay đổi số trong đoạn sửa → ca số phải fail.
2. Bỏ từ chối DOCTYPE/ENTITY → ca XXE phải fail.
3. Coi đoạn xoá là đoạn thêm (đảo added/removed) → ca xoá phải fail.
