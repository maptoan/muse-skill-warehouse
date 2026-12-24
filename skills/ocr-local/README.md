# ocr-local

Đo CER/WER và kiểm trường tiền/ngày/ID trên text OCR đầu vào, offline; không cài/chạy engine OCR.

Kho đích: Cả 2 (staging, chưa vào kho). Xem `SKILL.md` cho cổng an toàn/quy trình/giới hạn.

```bash
python3 scripts/ocr_check.py examples/pair-good.json
python3 -m unittest discover -s tests
python3 tests/run_mutations.py
```

Ví dụ trong `examples/` đều là dữ liệu giả. Script Python stdlib, offline.
