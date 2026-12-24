# prompt-registry-local (staging lô 3)

Clean-room, stdlib Python, local-first, dữ liệu giả. Trạng thái đề xuất A2-SUPERVISED khi vào kho.
Đọc `SKILL.md` trước khi dùng (cổng an toàn + giới hạn).

## Chạy thử

```bash
cd prompt-registry-local
python3 prompt_registry.py --root /tmp/registry-gia add tom-tat --file examples/prompt-v1.txt
python3 prompt_registry.py --root /tmp/registry-gia add tom-tat --file examples/prompt-v2.txt
python3 prompt_registry.py --root /tmp/registry-gia diff tom-tat 1 2
python3 prompt_registry.py --root /tmp/registry-gia verify
```

## Test + mutation

```bash
python3 -m unittest discover -s tests -v
python3 tests/mutation.py
```

Script chính: `prompt_registry.py`. Examples giả trong `examples/`, tests đối kháng trong `tests/`.
Không mạng, không secret/dữ liệu thật.
