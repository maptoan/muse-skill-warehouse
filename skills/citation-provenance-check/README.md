# citation-provenance-check

Đối chiếu trích dẫn nguyên văn và số liệu về nguồn khai báo; đánh dấu MISMATCH/UNTRACEABLE/UNVERIFIABLE.

Kho đích: Cả 2 (staging, chưa vào kho). Xem `SKILL.md` cho cổng an toàn/quy trình/giới hạn.

```bash
python3 scripts/citation_check.py examples/check.json
python3 -m unittest discover -s tests
python3 tests/run_mutations.py
```

Ví dụ trong `examples/` đều là dữ liệu giả. Script Python stdlib, offline.
