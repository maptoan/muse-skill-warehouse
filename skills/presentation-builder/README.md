# presentation-builder

Sinh PPTX tối thiểu chỉnh sửa được bằng zip/XML stdlib từ outline JSON, kèm QA tràn chữ heuristic.

Kho đích: Chung (staging, chưa vào kho). Xem `SKILL.md` cho cổng an toàn/quy trình/giới hạn.

```bash
python3 scripts/presentation_builder.py examples/outline.json -o /tmp/sample.pptx
python3 -m unittest discover -s tests
python3 tests/run_mutations.py
```

Ví dụ trong `examples/` đều là dữ liệu giả. Script Python stdlib, offline.
