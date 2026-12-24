# secret-scan-redacted-gate

Quét secret file/diff chỉ định, output chỉ vị trí + đuôi che, gate PASS/FAIL.

```bash
python3 scripts/secret_scan.py examples/cau-hinh-gia.txt
python3 scripts/secret_scan.py --diff examples/thay-doi-gia.diff
python3 -m unittest discover -s tests -v
```

Ví dụ chỉ chứa placeholder; mẫu giả chứa FAKE nằm trong tests, sinh tại runtime.
