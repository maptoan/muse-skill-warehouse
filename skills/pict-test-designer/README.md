# pict-test-designer

Thiết kế ca test pairwise (2-way covering array) từ tham số/giá trị/ràng buộc cấm tổ hợp, xác định, kiểm phủ bằng brute-force.

Kho đích: Chung (staging, chưa vào kho). Xem `SKILL.md` cho cổng an toàn/quy trình/giới hạn.

```bash
python3 scripts/pairwise.py examples/model.json
python3 -m unittest discover -s tests
python3 tests/run_mutations.py
```

Ví dụ trong `examples/` đều là dữ liệu giả. Script Python stdlib, offline, chỉ đọc.
