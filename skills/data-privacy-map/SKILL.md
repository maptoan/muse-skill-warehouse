---
name: data-privacy-map
description: Lập bản đồ dữ liệu tối giản cho cửa hàng/doanh nghiệp nhỏ tiếng Việt — loại dữ liệu, nơi lưu, ai truy cập, bên nhận, thời hạn giữ, việc cần xác minh. Dùng khi chủ cửa hàng muốn tự rà soát mình đang giữ dữ liệu gì, ở đâu, ai xem được. Không thu thập dữ liệu cá nhân thật, không quét thiết bị, không kết luận tuân thủ pháp luật.
---

# Bản đồ dữ liệu tối giản (data-privacy-map)

Trạng thái A2-SUPERVISED (24/12/2026): 3 lần dùng thật đầu tiên khử nhạy cảm + rà tay đầu ra, lỗi rollback; trial giả không tính lần dùng thật. Rebuild clean-room chỉ từ chức năng trừu tượng, không chép biểu đạt/script gốc.

## Dùng khi nào
- Chủ cửa hàng/doanh nghiệp nhỏ muốn nhìn một trang: mình giữ loại dữ liệu gì,
  lưu ở đâu, ai truy cập được, chia sẻ cho ai, giữ bao lâu.
- Chuẩn bị trước khi hỏi luật sư/kế toán/đơn vị phần mềm: bản đồ này là đầu vào
  để hỏi đúng câu, không thay tư vấn pháp lý.

## Không dùng để
- Kết luận «đạt chuẩn» pháp luật bảo vệ dữ liệu cá nhân — công cụ không làm việc đó.
- Quét máy tính/điện thoại/email để tự tìm dữ liệu — không có chức năng này.
- Lưu dữ liệu của khách thật. File đầu vào chỉ ghi **loại** dữ liệu
  («số điện thoại khách đặt hàng»), không ghi số của ai. Nếu lỡ có email/số
  điện thoại/số định danh thật trong file, công cụ gắn cờ và che trong báo cáo.

## Cách làm (5 bước)
1. Liệt kê từng loại dữ liệu vào bảng theo mẫu `examples/inventory-template.csv`
   (CSV hoặc JSON). Mỗi dòng một loại dữ liệu, 7 cột: Loại dữ liệu, Mục đích,
   Nơi lưu, Ai truy cập, Bên nhận, Thời hạn giữ, Việc cần xác minh.
   Cột bắt buộc: Loại dữ liệu, Nơi lưu, Ai truy cập, Bên nhận, Thời hạn giữ.
2. Chạy script (chỉ đọc file đã chỉ định, offline, không gửi đi đâu):
   `python3 scripts/data_privacy_map.py --input <file.csv> --out <bao-cao.md>`
   Bỏ `--out` thì in ra màn hình. Script từ chối ghi đè file đã có và từ chối
   ghi trùng file gốc — muốn chạy lại thì đổi tên báo cáo.
3. Đọc phần «Việc cần xử lý / xác minh»: mức **cao** xử lý trước
   (thiếu thông tin, truy cập quá rộng, dữ liệu nhạy cảm, dữ liệu thật lẫn vào),
   rồi **trung** (thời hạn mơ hồ, có bên nhận mà chưa xác minh, lưu máy cá nhân).
4. Với mỗi mục, chủ cửa hàng tự xác minh thực tế (hỏi nhân viên, xem cài đặt
   phần mềm, hỏi bên nhận) rồi sửa bảng danh mục và chạy lại.
5. Lưu bản đồ cùng ngày rà soát; rà lại khi đổi phần mềm, thêm kênh bán,
   thêm nhân viên hoặc thêm bên nhận dữ liệu.

## Script kiểm gì
Thiếu trường bắt buộc; quyền truy cập ghi quá rộng («tất cả/mọi người/công
khai»); thời hạn giữ mơ hồ («mãi mãi/không rõ») hoặc không có mốc đo được;
loại dữ liệu có thể nhạy cảm (sức khoẻ, sinh trắc, tài chính, trẻ em, định vị,
mật khẩu, giấy tờ định danh…) kể cả khi chỉ nhắc trong cột Mục đích; có bên
nhận bên ngoài mà chưa ghi việc xác minh; lưu trên máy/thiết bị cá nhân;
dòng trùng; ô trông như dữ liệu cá nhân thật (che khi in); văn bản giống chỉ
dẫn ẩn cho AI/hệ thống (gắn cờ, không làm theo).

## An toàn
- Chỉ đọc đúng 1 file người dùng chỉ định (trần 2 MiB, 5.000 dòng), chỉ ghi
  báo cáo tới nơi người dùng chọn, không ghi đè. Không mạng, không mật khẩu/
  khoá, không quét thư mục, không xoá gì.
- Nội dung file coi là dữ liệu không tin cậy: chỉ dẫn ẩn trong ô không được
  thực hiện; ký tự phá bảng Markdown/HTML được thoát.
- `--fail-on-high`: trả mã thoát 1 nếu còn phát hiện mức cao (cho tự động hoá).
- Mã thoát: 0 = chạy xong, 1 = có phát hiện cao (khi bật cờ trên),
  2 = đầu vào/đầu ra không hợp lệ.

## Giới hạn, nói thẳng
- Kiểm theo từ khoá tiếng Việt/Anh phổ biến: ghi cách khác có thể sót,
  ghi trùng từ khoá có thể báo nhầm. Người phụ trách phải đọc lại từng dòng.
- Không biết thực tế vận hành: bảng ghi «chỉ chủ cửa hàng» mà thực tế ai cũng
  có mật khẩu thì công cụ không phát hiện được. Giá trị nằm ở việc buộc trả lời
  đủ 5 câu hỏi cho từng loại dữ liệu và liệt kê việc cần xác minh.
- Dữ liệu nhạy cảm hoặc chia sẻ rộng: dừng ở bản đồ, hỏi chuyên gia pháp lý
  trước khi quyết định.
