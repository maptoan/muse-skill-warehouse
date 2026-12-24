# data-privacy-map — bản đồ dữ liệu tối giản

Trạng thái A2-SUPERVISED (24/12/2026): 3 lần dùng thật đầu tiên khử nhạy cảm + rà tay đầu ra, lỗi thì rollback. Trial giả không tính lần dùng thật.

Chạy thử dữ liệu giả: `python3 scripts/data_privacy_map.py --input examples/inventory-clean.csv`

Chỉ đọc đúng 1 file danh mục bạn chỉ định (chỉ ghi loại dữ liệu, không ghi dữ liệu của ai), chỉ ghi báo cáo nơi bạn chọn, không ghi đè. Không mạng, không quét thiết bị, không kết luận tuân thủ pháp luật. Xoá kết quả như file thường.
