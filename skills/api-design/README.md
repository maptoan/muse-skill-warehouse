# api-design

Thiết kế và rà soát REST API: resource, status, pagination, định dạng lỗi, versioning, rate-limit, idempotency.

Kho đích: Cả 2 (staging, chưa vào kho). Xem `SKILL.md` cho cổng an toàn/quy trình/giới hạn.

```bash
python3 scripts/api_design_check.py examples/design-good.json
python3 -m unittest discover -s tests
python3 tests/run_mutations.py
```

Ví dụ trong `examples/` đều là dữ liệu giả. Script Python stdlib, offline, chỉ đọc.
