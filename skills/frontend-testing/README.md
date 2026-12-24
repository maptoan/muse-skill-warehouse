# frontend-testing

Chống flaky test frontend: quét tĩnh mầm flaky, phân tích lịch sử chạy, isolation/retry/quarantine. Bổ sung cho frontend-qa-checklist, không lặp click-path/mobile.

Kho đích: Chung (staging, chưa vào kho). Xem `SKILL.md` cho cổng an toàn/quy trình/giới hạn.

```bash
python3 scripts/flaky_scan.py examples/clean.spec.js && python3 scripts/flaky_scan.py --runs examples/runs.json
python3 -m unittest discover -s tests
python3 tests/run_mutations.py
```

Ví dụ trong `examples/` đều là dữ liệu giả. Script Python stdlib, offline, chỉ đọc.
