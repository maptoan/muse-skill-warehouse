# markitdown-local

Chuyển text/html/csv/json/docx sang Markdown local có provenance và cảnh báo mất mát, không thực thi JS/macro.

Kho đích: Chung (staging, chưa vào kho). Xem `SKILL.md` cho cổng an toàn/quy trình/giới hạn.

```bash
python3 scripts/markitdown_local.py examples/sample.html --json
python3 -m unittest discover -s tests
python3 tests/run_mutations.py
```

Ví dụ trong `examples/` đều là dữ liệu giả. Script Python stdlib, offline.
