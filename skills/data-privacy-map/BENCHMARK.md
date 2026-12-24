# Benchmark — data-privacy-map (rebuild clean-room, 24/12/2026)

Dữ liệu giả toàn bộ. Script Python stdlib, offline, chỉ đọc 1 file chỉ định.

## Trial
| Hạng mục | Kết quả |
|---|---|
| Unit test (`python3 -m unittest discover -s tests`) | 24/24 xanh |
| Ví dụ sạch (`examples/inventory-clean.csv`, 4 dòng) | 0 phát hiện (0 báo nhầm) |
| Ví dụ cấy lỗi (`examples/inventory-planted.csv`, 5 dòng, 10 lớp lỗi) | Bắt 10/10 lớp: thiếu trường, truy cập rộng, thời hạn mơ hồ, bên nhận thiếu xác minh, dữ liệu nhạy cảm, nhạy cảm thiếu xác minh, lưu máy cá nhân, dữ liệu thật lẫn vào (che khi in), chỉ dẫn ẩn, trùng dòng |
| JSON + CSV dấu `;` + tiêu đề tiếng Anh | Đọc đúng |
| File hỏng/biên | Thiếu cột, file rỗng, sai đuôi, JSON hỏng, thừa cột, vượt trần kích thước: đều từ chối mã 2, không crash |
| Đối kháng | Chỉ dẫn ẩn trong ô bị gắn cờ không làm theo; ký tự phá Markdown/HTML thoát; email + số điện thoại (kể cả viết cách quãng) che khỏi báo cáo MD lẫn JSON; ghi đè đầu ra và ghi trùng gốc bị từ chối |
| Quy mô giả | 2.010 dòng (2.000 sạch + 10 cấy truy cập rộng/giữ «mãi mãi»): 0,63 giây, bắt 10/10 cả hai lớp, 0 báo nhầm trên 2.000 dòng sạch |
| Mutation test logic chính (bản sao ở /tmp) | 3/3 mutation bị test bắt: tắt kiểm truy cập rộng (2 test đỏ), tắt che dữ liệu cá nhân (3 đỏ), xoá danh sách nhạy cảm (3 đỏ) |

## Giá trị bổ sung so cách phổ thông (trung thực)
- So checklist giấy/Word 5 câu hỏi: checklist hỏi được cùng câu, nhưng không
  ép trả lời đủ từng dòng, không tự liệt kê chỗ thiếu/mơ hồ, không che dữ liệu
  thật lỡ lẫn vào. Script thắng ở tính lặp lại được và danh sách việc cần xác
  minh sinh tự động; thua ở chi phí đầu: vẫn phải tự liệt kê danh mục, đó mới
  là phần tốn công nhất và script không làm thay được.
- So bảng tính tự kẻ: bảng tính hiển thị đẹp hơn, nhưng kiểm thiếu/mơ hồ phải
  tự viết công thức từng cột và dễ sót khi thêm dòng. Script không cần cài đặt,
  chạy lại sau mỗi lần sửa cho kết quả so sánh được.
- Không thay tư vấn pháp lý, không quét thiết bị, không biết thực tế vận hành.
  Giá trị thật là kỷ luật rà soát cho cửa hàng nhỏ, không phải «chứng nhận».

## Giới hạn đo được
Kiểm theo từ khoá: cách ghi lạ có thể sót (đã giảm bằng khớp bỏ dấu + biên từ
+ quét cả cột Mục đích cho dữ liệu nhạy cảm). Chưa trial với danh mục thật của
cửa hàng nào; cần 1–3 lượt dùng thật có giám sát (A2) để đo báo nhầm ngoài đời.
