# learn-from-materials

Biến tài liệu thành bài học có trích nguồn theo đoạn và câu hỏi ôn tập, chỉ dùng nội dung trong tài liệu.

Kho đích dự kiến: Chung (staging lô 8, chưa vào kho/registry).

## Chạy thử
```bash
python3 scripts/learn_from_materials.py examples/tai-lieu-gia.md
python3 -m unittest discover -s tests
python3 tests/run_mutations.py
```

Ví dụ trong `examples/` là dữ liệu giả. Chi tiết cổng an toàn/quy trình/giới hạn: xem `SKILL.md`.
