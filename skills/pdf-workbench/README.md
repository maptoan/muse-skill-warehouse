# pdf-workbench — kiểm tra PDF từ bản trích xuất

Trả lời nhanh: tài liệu có đủ trang không, trang nào trống/tràn lề, bảng
và form có chỗ nào đáng ngờ, metadata có thiếu không — trước khi bạn
ký/gửi/nộp bằng quy trình riêng.

## Dùng trong 5 phút (dữ liệu giả)

```bash
python3 scripts/pdf_workbench.py examples/trich-xuat-mau.json --out bao-cao-mau.md
python3 scripts/pdf_workbench.py examples/trich-xuat-co-loi.json --out bao-cao-loi.md
```

Bản mẫu sạch; bản cấy lỗi bắt hơn 10 lớp lỗi gồm JavaScript/tệp đính kèm
(điểm chặn), trùng trang, trang trống, form trùng tên.

## Đầu vào của bạn

JSON theo mẫu trong `examples/`, hoặc text thuần ngăn trang bằng
`--- PAGE n ---`. Script không mở file PDF trực tiếp: bạn tự trích xuất
bằng công cụ bạn tin, rồi script kiểm bản trích xuất đó. Không đưa mật
khẩu/token vào bản trích xuất.

## Minh bạch quyền và dữ liệu

- Đọc: đúng một file JSON/text bạn chỉ định, tối đa 1MB.
- Ghi: đúng một file báo cáo Markdown; không ghi đè đầu vào/báo cáo cũ
  khi chưa có `--force`.
- Không mạng, không cloud, không cài đặt, không chạy JavaScript, không mở
  tệp đính kèm, không ký/gửi/nộp, không kiểm chứng chữ ký.
- Xoá kết quả: xoá file báo cáo và bản trích xuất như file thường.

## Kiểm chứng

```bash
python3 -m unittest discover -s tests
python3 tests/mutation_test.py
```

## Giới hạn

Không thay việc nhìn trực quan bản render (checklist nằm trong báo cáo),
không phán nội dung/pháp lý/chữ ký. Trang quét ảnh sẽ bị gắn cờ text
ngắn để bạn nhìn tay.
