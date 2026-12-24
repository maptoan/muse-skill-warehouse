# openapi-lint

Lint OpenAPI 3.x JSON/YAML đơn giản local: operationId, response, path param, $ref, security, cảnh báo endpoint/server nội bộ và chuyển đổi 2.0.

Kho đích: Chung (staging, chưa vào kho). Xem `SKILL.md` cho cổng an toàn/quy trình/giới hạn.

```bash
python3 scripts/openapi_lint.py examples/spec-good.yaml
python3 -m unittest discover -s tests
python3 tests/run_mutations.py
```

Ví dụ trong `examples/` đều là dữ liệu giả. Script Python stdlib, offline, chỉ đọc.
