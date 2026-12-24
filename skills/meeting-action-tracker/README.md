# meeting-action-tracker

Trích việc, chủ việc và hạn từ biên bản họp; cảnh báo trễ/sắp hạn theo ngày khai tường minh, không bịa hạn.

Kho đích dự kiến: Cả 2 (bản generic; bản gắn quy trình riêng để kho riêng) (staging lô 8, chưa vào kho/registry).

## Chạy thử
```bash
python3 scripts/meeting_actions.py examples/bien-ban-gia.md --today 2026-12-24
python3 -m unittest discover -s tests
python3 tests/run_mutations.py
```

Ví dụ trong `examples/` là dữ liệu giả. Chi tiết cổng an toàn/quy trình/giới hạn: xem `SKILL.md`.
