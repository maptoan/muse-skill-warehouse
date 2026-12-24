# spreadsheet-audit — kiểm bảng tính chỉ đọc

Trạng thái A2-SUPERVISED (24/12/2026): 3 lần dùng thật đầu tiên khử nhạy cảm + rà tay đầu ra, lỗi thì rollback. Trial giả không tính lần dùng thật.

Chạy thử dữ liệu giả: `python3 scripts/spreadsheet_audit.py --input examples/sales-clean.csv`

Chỉ đọc đúng 1 file CSV/XLSX bạn chỉ định, chỉ ghi báo cáo nơi bạn chọn, không ghi đè, không sửa file gốc, không chạy macro/mở link ngoài. Bất thường phải đối chiếu chứng từ, không kết luận gian lận.
