# call-summary

Transcript cuộc gọi thành tóm tắt, quyết định, việc tiếp theo và nháp email — duyệt trước khi gửi, không tự gửi.

Kho đích dự kiến: Chung (staging lô 8, chưa vào kho/registry).

## Chạy thử
```bash
python3 scripts/call_summary.py examples/transcript-gia.txt
python3 -m unittest discover -s tests
python3 tests/run_mutations.py
```

Ví dụ trong `examples/` là dữ liệu giả. Chi tiết cổng an toàn/quy trình/giới hạn: xem `SKILL.md`.
