# Benchmark — spreadsheet-audit (rebuild clean-room, 24/12/2026)

Dữ liệu giả toàn bộ. Script Python stdlib, offline, chỉ đọc; XLSX qua zip+XML,
không macro/link ngoài/công thức.

## Trial
| Hạng mục | Kết quả |
|---|---|
| Unit test (`python3 -m unittest discover -s tests`) | 28/28 xanh |
| Ví dụ sạch (`examples/sales-clean.csv`, 10 dòng + tổng khớp) | 0 lỗi, 0 bất thường |
| Ví dụ cấy lỗi (`examples/sales-planted.csv`, 15 dòng + tổng lệch) | Bắt 14/14 lớp: trùng dòng, trùng mã, ngày không tồn tại, số tiền viết chữ, lệch tổng (kèm số lệch), thiếu mã, thiếu ngày, công thức chèn, chỉ dẫn ẩn, số âm, ngày tương lai, số bất thường, số 0, cột số mơ hồ |
| Tiền VN | `1.234.567` / `1.234.567,89` / `1,234,567.89` / `1234,56` / `(1.234.000)` / `1.234.000 đ` / `₫1.234.000` đọc đúng; chữ lẫn số bị từ chối; cột thuần VN không gắn cờ mơ hồ nhiễu |
| XLSX dựng giả bằng zip+XML | Đọc giá trị + ngày serial theo style + đối soát tổng; ô công thức gắn cờ dùng giá trị đệm; macro giả + link ngoài gắn cờ không chạy; chọn sheet theo tên; zip-bomb giả và XML DOCTYPE bị từ chối |
| File hỏng/biên | XLSX không phải ZIP, đuôi .xls, file rỗng, vượt trần: từ chối mã 2, không crash |
| Đối kháng | Công thức chèn và chỉ dẫn ẩn gắn cờ, không làm theo; ghi đè đầu ra/ghi trùng gốc bị từ chối; ghi chú «- Giao hàng…» và chữ «Tổng» ở cột nội dung không báo nhầm (hồi quy panel) |
| Quy mô giả | 20.021 dòng (20.000 sạch + 20 dòng trùng cấy + dòng tổng): 1,15 giây, bắt trùng dòng 20/20, trùng mã 20/20, lệch tổng do phần trùng gây ra |
| Mutation test logic chính (bản sao ở /tmp) | 3/3 mutation bị test bắt: nới ngưỡng lệch tổng (2 test đỏ), tắt trùng mã (2 đỏ), nới ngưỡng bất thường IQR (1 đỏ) |

## Giá trị bổ sung so công cụ phổ thông (trung thực)
- Excel/Google Sheets làm được từng phần: SUM đối soát, Remove Duplicates,
  conditional formatting tìm trùng, lọc ngày. Nhưng phải thao tác tay từng
  bước, Remove Duplicates là phá huỷ dữ liệu, và không có sẵn kiểm: số tiền
  VN mơ hồ khi trộn cách viết, ngày trộn định dạng, công thức chèn, chỉ dẫn
  ẩn, macro/link ngoài trong file nhận từ người khác. Script gom các kiểm đó
  thành một lượt chỉ-đọc, lặp lại được, báo cáo phân biệt lỗi/bất thường.
- File nhỏ vài chục dòng kiểm một lần: mở Excel nhìn trực tiếp nhanh hơn học
  lệnh. Script thắng khi file lớn, kiểm định kỳ, hoặc nhận file từ bên ngoài
  chưa tin cậy.
- Không hiểu nghiệp vụ riêng, không tính lại công thức, ngày XLSX phụ thuộc
  định dạng ô. Bất thường thống kê cố ý dùng ngưỡng xa (3×IQR) nên lỗi vừa
  phải có thể lọt; đổi lại ít báo nhầm đơn lớn thật.

## Giới hạn đo được
Chưa trial trên file xuất thật từ phần mềm bán hàng/kế toán VN nào (mỗi phần
mềm một kiểu tiêu đề/định dạng). Cần 1–3 lượt dùng thật có giám sát (A2),
ưu tiên file xuất thật đã ẩn danh, để đo báo nhầm và bổ sung tên cột.
