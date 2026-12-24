# git-guardrails (staging lô 3)

Clean-room, stdlib Python, local-first, dữ liệu giả. Trạng thái đề xuất A2-SUPERVISED khi vào kho.
Đọc `SKILL.md` trước khi dùng (cổng an toàn + giới hạn).

## Chạy thử

```bash
cd git-guardrails
python3 git_guardrails.py --file examples/lenh-gia.txt  # exit 2 vi co lenh BLOCK mau
python3 git_guardrails.py "git reset --hard" --json
```

## Test + mutation

```bash
python3 -m unittest discover -s tests -v
python3 tests/mutation.py
```

Script chính: `git_guardrails.py`. Examples giả trong `examples/`, tests đối kháng trong `tests/`.
Không mạng, không secret/dữ liệu thật.
