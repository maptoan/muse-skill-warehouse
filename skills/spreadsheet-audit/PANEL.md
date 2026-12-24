# Panel 2 vòng — spreadsheet-audit (24/12/2026)

Điều kiện chạy: agent ở depth tối đa, không spawn thêm được, nên vòng 1 tự
phân hai vai độc lập (rủi ro / tối ưu) rà trên script + probe ca biên thật,
vòng 2 phân xử từng mục. Clean-room: không đọc/chép/chạy script gốc, chỉ
chức năng trừu tượng trong brief.

## Vòng 1 — vai rủi ro
- R1. Cờ «số mơ hồ» gắn mọi số tiền VN dạng `150.000` (10 cờ nhiễu trên ví dụ
  sạch) — người dùng sẽ bỏ qua báo cáo. Phát hiện lúc smoke.
- R2. Chữ «Tổng» ở cột nội dung bị coi là dòng tổng, gây lệch tổng giả và loại
  dòng thật khỏi kiểm tra. Probe xác nhận.
- R3. Ghi chú «- Giao hàng buổi chiều» bị gắn cờ công thức chèn. Probe xác nhận.
- R4. Cột «Mã sản phẩm» tự nhận diện thành mã giao dịch (gợi ý «mã» khớp chứa)
  → trùng sản phẩm báo thành trùng giao dịch.
- R5. XLSX: đường dẫn sheet tuyệt đối `/xl/...` dựng sai; XML chứa DOCTYPE có
  nguy cơ entity expansion; đầu ra symlink treo crash traceback.
- R6. Macro/link ngoài/công thức: phải chắc chắn chỉ gắn cờ, không thực thi/
  không tính lại; giá trị đệm cũ phải được cảnh báo.

## Vòng 1 — vai tối ưu
- O1. Gộp cờ số mơ hồ thành một phát hiện cấp cột thay vì từng dòng.
- O2. `--fail-on-error` cho kiểm định kỳ tự động.
- O3. Tự sửa file (xoá dòng trùng, sửa tổng) cho tiện.
- O4. Thêm thư viện openpyxl để đọc XLSX đầy đủ hơn.
- O5. Tính lại công thức để đối soát chính xác tuyệt đối.

## Vòng 2 — phân xử
- Nhận R1+O1: chỉ gắn cờ mơ hồ khi cột trộn số thập phân kiểu Anh, gộp một
  phát hiện cấp cột kèm danh sách dòng. Ví dụ sạch về 0 phát hiện, có test
  cột thuần VN không nhiễu.
- Nhận R2: nhãn tổng chỉ tính ở 2 cột đầu, giới hạn ghi trong SKILL.md.
- Nhận R3: công thức chèn chỉ khi bắt đầu `= + @` hoặc `-<số><toán tử>`.
- Nhận R4: gợi ý cột ngắn (<4 ký tự: mã/id/giá) chỉ khớp chính xác tên cột.
- Nhận R5: chuẩn hoá đường dẫn sheet, chặn DOCTYPE trong XML XLSX, bắt
  OSError khi ghi đầu ra trả mã 2. Có test DOCTYPE.
- Nhận R6: macro/link ngoài gắn cờ cảnh báo file, công thức gắn cờ kèm lưu ý
  giá trị đệm; test XLSX giả chứa cả ba, không thực thi gì.
- Nhận O2: --fail-on-error + test.
- Từ chối O3: phá nguyên tắc chỉ đọc, xoá nhầm dòng hợp lệ là thiệt hại thật.
- Từ chối O4: brief yêu cầu stdlib; zip+XML đủ cho phạm vi, ít bề mặt tấn công.
- Từ chối O5: tính công thức là thực thi nội dung file không tin cậy; giá trị
  đệm + cảnh báo là cân bằng đúng cho kiểm rà soát.

## Kiểm chứng sau sửa
28/28 test xanh (gồm 5 test hồi quy panel), ví dụ sạch 0 phát hiện, ví dụ cấy
bắt 14/14 lớp, mutation 3/3 bị bắt, benchmark 20.021 dòng 1,15 giây.
Chi tiết BENCHMARK.md.

## Verdict
**Đạt A2 (dùng có giám sát)** cho đối soát sổ bán hàng/thu chi CSV/XLSX.
Điều kiện: bất thường phải đối chiếu chứng từ trước khi kết luận, file xuất
thật từ phần mềm mới cần kiểm tên cột nhận diện đúng, 1–3 lượt dùng thật đầu
tiên ghi lại báo nhầm/sót trước khi nâng mức.
