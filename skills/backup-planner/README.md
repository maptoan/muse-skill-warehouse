# backup-planner — phiếu sẵn sàng khôi phục

Giúp gia đình/văn phòng nhỏ trả lời: dữ liệu quan trọng đang có mấy bản sao, ở đâu, ai phụ trách, người khác có lấy lại được một tệp không, lần khôi phục thử gần nhất là khi nào.

## Dùng trong 5 phút (dữ liệu giả)

```bash
python3 backup_planner.py examples/khai-bao-mau.json --out phieu-mau.md
```

Mở `phieu-mau.md`: kết luận sẵn sàng, ba việc làm tiếp theo, trang khẩn cấp in dán nơi dễ thấy, chi tiết từng nhóm dữ liệu, hạn khôi phục thử lại.

## Khai báo của bạn

Chép `examples/khai-bao-mau.json`, sửa thành dữ kiện của mình: người phụ trách, người dự phòng, từng nhóm dữ liệu với bản sao (loại, trong nhà/ngoài nhà/cloud, nơi để, ngày sao lưu gần nhất, có mã hoá không), các bước lấy lại dữ liệu viết cho người không chuyên, ngày khôi phục thử gần nhất và ai thử. Không biết thì để trống, phiếu sẽ cảnh báo. **Không ghi mật khẩu/khoá vào khai báo.**

## Minh bạch quyền và dữ liệu

- Đọc: đúng một file khai báo JSON bạn chỉ định, tối đa 256KB.
- Ghi: đúng một file phiếu Markdown nơi bạn chọn; không ghi đè khai báo, không ghi đè phiếu cũ khi chưa xác nhận.
- Không mạng, không quét thư mục, không đọc mật khẩu/khoá, không chạy sao lưu/xoá/phục hồi.
- Xoá kết quả: xoá file phiếu và file khai báo như file thường.

## Giới hạn

Phiếu đúng theo khai báo tự khai, không tự kiểm chứng bản sao có thật hay đọc được. Muốn chắc chắn phải khôi phục thử một tệp thật theo chu kỳ ghi trong phiếu. Công cụ không thay phần mềm sao lưu.
