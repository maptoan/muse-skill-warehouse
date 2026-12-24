# db-migration-diff-check (staging lô 7)

Bản staging chờ tích hợp kho; chưa vào registry/custom-skills.
Chạy: `python3 scripts/migcheck.py examples/migration-gia.sql`
Test: `python3 -m unittest discover -s tests -v` · Mutation: `python3 tests/mutation_check.py`
Ví dụ trong `examples/` là dữ liệu giả hoàn toàn.
