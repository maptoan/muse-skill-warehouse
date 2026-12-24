# ship-learn-next

Kế hoạch thực hành đo được: sản phẩm nhỏ, việc hằng ngày có metric/mục tiêu/bằng chứng, vòng phản hồi theo giai đoạn.

Kho đích dự kiến: Chung (staging lô 8, chưa vào kho/registry).

## Chạy thử
```bash
python3 scripts/ship_learn_next.py examples/ke-hoach-gia.json
python3 -m unittest discover -s tests
python3 tests/run_mutations.py
```

Ví dụ trong `examples/` là dữ liệu giả. Chi tiết cổng an toàn/quy trình/giới hạn: xem `SKILL.md`.
