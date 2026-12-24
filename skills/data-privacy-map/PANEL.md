# Panel 2 vòng — data-privacy-map (24/12/2026)

Điều kiện chạy: agent ở depth tối đa, không spawn thêm được, nên vòng 1 tự
phân hai vai độc lập (rủi ro / tối ưu) rà trên script + probe ca biên thật,
vòng 2 phân xử từng mục. Clean-room: không đọc/chép/chạy script gốc, chỉ
chức năng trừu tượng trong brief.

## Vòng 1 — vai rủi ro
- R1. Dữ liệu nhạy cảm chỉ nhắc trong cột Mục đích (loại dữ liệu ghi chung
  chung) bị sót. Probe xác nhận.
- R2. Số điện thoại viết cách quãng lọt vào báo cáo không bị che. Probe xác nhận.
- R3. «Vị trí kệ hàng» bị gắn cờ nhạy cảm cao (từ khoá «vị trí» quá rộng);
  khớp chuỗi con còn gây nhầm kiểu «public» trong «public relations»,
  «tuỳ» trong «tuỳ chọn». Probe xác nhận ca kệ hàng.
- R4. Đầu ra là symlink treo: `exists()` sai, mở file crash traceback thay vì
  lỗi sạch.
- R5. Nguy cơ người dùng hiểu báo cáo sạch = đạt chuẩn pháp lý.
- R6. Trùng dòng bị sót khi một trường trong khoá trùng bị trống (phát hiện
  lúc smoke ví dụ cấy lỗi).

## Vòng 1 — vai tối ưu
- O1. Thêm mẫu danh mục trống để cửa hàng bắt đầu nhanh.
- O2. `--fail-on-high` cho tự động hoá/nhắc việc định kỳ.
- O3. Tự quét thư mục/máy để tự lập danh mục.
- O4. Chấm điểm tuân thủ % cho dễ hiểu.
- O5. Dùng mô hình ngôn ngữ phân loại nhạy cảm thay từ khoá.

## Vòng 2 — phân xử
- Nhận R1: quét nhạy cảm trên Loại dữ liệu + Mục đích. Test hồi quy thêm.
- Nhận R2: regex số điện thoại nhận dấu cách/chấm ngăn cách; test che số cách quãng.
- Nhận R3: bỏ «vị trí» trần (giữ «vị trí của khách/định vị/GPS»), khớp cụm theo
  biên từ cho nhạy cảm/truy cập rộng/thời hạn mơ hồ, bỏ «tuỳ» trần.
- Nhận R4: bắt OSError khi ghi đầu ra, trả mã 2 kèm thông báo.
- Nhận R5: SKILL.md + đầu báo cáo ghi rõ không phải kết luận pháp lý; báo cáo
  sạch vẫn dặn đọc lại từng dòng.
- Nhận R6: khoá trùng gồm 5 trường, chỉ cần Loại dữ liệu không trống.
- Nhận O1 (examples/inventory-template.csv), O2 (--fail-on-high + test).
- Từ chối O3: ngoài phạm vi brief, xâm phạm riêng tư, rủi ro cao.
- Từ chối O4: điểm % tạo cảm giác đạt chuẩn giả, nguy hiểm hơn lợi ích.
- Từ chối O5: phá offline/local-first, không tất định, dữ liệu danh mục nhạy
  cảm không nên gửi ra ngoài; từ khoá minh bạch, kiểm chứng được.

## Kiểm chứng sau sửa
24/24 test xanh (gồm 4 test hồi quy panel), ví dụ sạch 0 phát hiện, ví dụ cấy
bắt 10/10 lớp, mutation 3/3 bị bắt, benchmark 2.010 dòng 0,63 giây.
Chi tiết BENCHMARK.md.

## Verdict
**Đạt A2 (dùng có giám sát)** cho cửa hàng/doanh nghiệp nhỏ tự rà soát.
Điều kiện: người phụ trách đọc lại từng dòng, không dùng làm kết luận pháp lý,
danh mục không chứa dữ liệu thật, 1–3 lượt dùng thật đầu tiên ghi lại báo
nhầm/sót để bổ sung từ khoá trước khi nâng mức.
