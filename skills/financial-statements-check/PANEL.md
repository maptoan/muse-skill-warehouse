# Panel 2 vòng nội bộ — financial-statements-check

Điều kiện chạy: một agent tự phân hai vai độc lập (rủi ro / tối ưu) ở
vòng 1 trên script + trial dữ liệu giả và ca đối kháng thật, vòng 2 phân
xử từng mục. Clean-room: chỉ chức năng trừu tượng trong brief, không
đọc/chép/chạy bản gốc, không thông tin riêng.

## Vòng 1 — vai rủi ro

- R1. Số `(1.234)` đọc thành -1,234 thay vì -1234: quy ước nghìn/thập
  phân mơ hồ làm sai mọi phép kiểm. Trial xác nhận (1 test đỏ).
- R2. Ví dụ mẫu tự lệch đẳng thức do sửa số hàng loạt chạm nhầm vốn chủ
  sở hữu; ví dụ "sạch" mà đỏ thì người dùng mất niềm tin. Trial xác nhận.
- R3. Thiếu số kỳ trước cho chỉ tiêu bảng cân đối gây cảnh báo nhiễu nếu
  ví dụ không đủ hai kỳ.
- R4. Báo cáo sạch bị hiểu là kết luận kiểm toán/khuyến nghị đầu tư.
- R5. Công thức bảng tính trong CSV bị tính hoặc lọt vào báo cáo.
- R6. Biến động trên nền âm tính sai dấu phần trăm.

## Vòng 1 — vai tối ưu

- O1. Chấm điểm sức khoẻ doanh nghiệp / xếp hạng đầu tư.
- O2. Tự tải báo cáo tài chính từ mạng theo mã chứng khoán.
- O3. Ngưỡng biến động chỉnh được + `--fail-on-block`.
- O4. Câu hỏi kiểm chứng tự sinh cho từng điểm lệch/thiếu nguồn.
- O5. Dự báo kỳ sau bằng ngoại suy.

## Vòng 2 — phân xử

- Nhận R1: quy ước ghi rõ — `1.234`/`1,234` là nghìn, `12,5` thập phân,
  `0.500` là 0,5; README/SKILL dặn viết số không mơ hồ khi khác quy ước.
- Nhận R2: sửa ví dụ, thêm đủ hai kỳ cho mọi chỉ tiêu, test ví dụ sạch
  bắt buộc 0 phát hiện.
- Nhận R3: giữ cảnh báo thiếu kỳ (đối chiếu cần hai kỳ) và làm ví dụ đủ
  hai kỳ thay vì hạ mức cảnh báo.
- Nhận R4: đầu báo cáo + SKILL/README ghi rõ không kiểm toán/không đầu
  tư; kết luận sạch kèm câu phủ định đó.
- Nhận R5: giá trị giống công thức bị gắn cờ, không tính, có test.
- Nhận R6: phần trăm biến động chia cho trị tuyệt đối kỳ trước, có test
  nền âm -100 → 100 là +200%.
- Từ chối O1, O5: ngoài brief, là phán đoán đầu tư trá hình.
- Từ chối O2: mạng + nguồn ngoài không kiểm chứng được trong skill này;
  số phải do người dùng nhập kèm trang/bảng nguồn.
- Nhận O3, O4.

## Kiểm chứng sau sửa

15/15 test xanh; ví dụ sạch 0 phát hiện; ví dụ cấy lỗi bắt 7 mã lỗi;
mutation 6/6 bị bắt (ngưỡng biến động, dung sai đẳng thức, công thức
cân đối, dấu biến động, đảo tỷ lệ thanh toán, trùng dòng).

## Verdict

**Đạt A2 (dùng có giám sát)** cho đối chiếu số học từ CSV tự nhập.
Điều kiện: 3 lần dùng thật đầu tiên truy tay vài số về trang/bảng gốc,
không dùng làm kết luận kiểm toán hay căn cứ đầu tư.
