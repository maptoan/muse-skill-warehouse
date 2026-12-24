# financial-statements-check — đối chiếu số liệu tài chính

Trả lời nhanh: số có khớp đẳng thức không, kỳ này lệch kỳ trước bao
nhiêu, tỷ lệ cơ bản là gì, số nào chưa truy được về trang/bảng nguồn —
kèm câu hỏi để hỏi nguồn số liệu.

## Dùng trong 5 phút (dữ liệu giả)

```bash
python3 scripts/financial_check.py examples/so-lieu-mau.csv --out bao-cao-mau.md
python3 scripts/financial_check.py examples/so-lieu-co-loi.csv --out bao-cao-loi.md
```

Bản mẫu sạch; bản cấy lỗi bắt trùng dòng, lệch đẳng thức tài sản,
thiếu nguồn, lẫn đơn vị, mẫu số 0, biến động lớn.

## CSV của bạn

Cột: `code,item,period,value,unit,source_page,source_table`. Một đơn vị
duy nhất. Số âm `-50` hoặc `(50)`. Số mơ hồ `1.234`/`1,234` đọc là
1234; `12,5` là 12,5; `0.500` là 0,5 — nếu báo cáo gốc dùng quy ước
khác, viết số không mơ hồ (vd `1.234,00` hoặc `1234`).

## Minh bạch quyền và dữ liệu

- Đọc: đúng một CSV bạn chỉ định, tối đa 1MB/5000 dòng.
- Ghi: đúng một báo cáo Markdown; không ghi đè khi chưa có `--force`.
- Không mạng, không kết luận kiểm toán, không khuyến nghị đầu tư.
- Xoá kết quả: xoá CSV và báo cáo như file thường. Số liệu nhạy cảm thì
  giữ CSV ở nơi bạn kiểm soát, đừng chia sẻ báo cáo kèm số gốc tuỳ tiện.

## Kiểm chứng

```bash
python3 -m unittest discover -s tests
python3 tests/mutation_test.py
```

## Giới hạn

Chỉ kiểm số học trên CSV tự nhập; không thay kiểm toán, không phán
doanh nghiệp tốt/xấu, không khuyên mua/bán.
