# accessibility-audit

Audit accessibility HTML tĩnh theo WCAG: alt, label, contrast khai báo, focus/tabindex, ARIA, heading, landmark.

Kho đích: Chung (staging, chưa vào kho). Xem `SKILL.md` cho cổng an toàn/quy trình/giới hạn.

```bash
python3 scripts/a11y_audit.py examples/good.html
python3 -m unittest discover -s tests
python3 tests/run_mutations.py
```

Ví dụ trong `examples/` đều là dữ liệu giả. Script Python stdlib, offline, chỉ đọc.
