# Panel 2 vòng nội bộ — pdf-workbench

Điều kiện chạy: một agent tự phân hai vai độc lập (rủi ro / tối ưu) ở
vòng 1 trên script + trial dữ liệu giả và ca đối kháng thật, vòng 2 phân
xử từng mục. Clean-room: chỉ chức năng trừu tượng trong brief, không
đọc/chép/chạy bản gốc, không thông tin riêng.

## Vòng 1 — vai rủi ro

- R1. Regex ngăn trang đặt cờ `(?m)` giữa biểu thức: text input crash.
  Trial xác nhận (1 test đỏ).
- R2. Escape Markdown quá tay (`_`, `.`, `-`) làm báo cáo khó đọc, mã lỗi
  bị biến dạng khi đối chiếu.
- R3. Người dùng tưởng báo cáo sạch = tài liệu an toàn/đúng chữ ký.
- R4. Bí mật lỡ nằm trong bản trích xuất có thể bị chép vào báo cáo.
- R5. JavaScript/tệp đính kèm chỉ cảnh báo nhẹ thì dễ bị bỏ qua.

## Vòng 1 — vai tối ưu

- O1. Tự mở/parse PDF nhị phân và OCR trang quét.
- O2. Tự ký/gửi/nộp sau khi kiểm sạch.
- O3. Chấm điểm chất lượng PDF theo phần trăm.
- O4. `--fail-on-block` cho tự động hoá.
- O5. Checklist render trực quan trang đầu/giữa/cuối trong báo cáo.

## Vòng 2 — phân xử

- Nhận R1: đưa `(?m)` lên đầu regex, test text input hồi quy xanh.
- Nhận R2: chỉ escape ký tự thật sự phá Markdown/HTML.
- Nhận R3: SKILL/README/đầu báo cáo ghi rõ không kiểm chữ ký/nội dung,
  kết quả sạch vẫn bắt buộc nhìn trực quan.
- Nhận R4: quét trường giống bí mật, BLOCK, không chép giá trị, có test.
- Nhận R5: JavaScript/tệp đính kèm là BLOCK, kết luận DỪNG, có test +
  mutation riêng cho từng cổng.
- Từ chối O1: ngoài brief, kéo theo parser/OCR/cài đặt và rủi ro mở file
  lạ; giữ đầu vào JSON/text trích xuất.
- Từ chối O2: ký/gửi/nộp là cổng phê duyệt riêng, không tự động hoá.
- Từ chối O3: điểm % tạo cảm giác đạt chuẩn giả.
- Nhận O4, O5.

## Kiểm chứng sau sửa

17/17 test xanh; ví dụ sạch 0 phát hiện; ví dụ cấy lỗi bắt 16 mã lỗi;
mutation 6/6 bị bắt (ngưỡng trang trống, cổng JavaScript, trùng trang,
quét bí mật, so số trang, cổng tệp đính kèm).

## Verdict

**Đạt A2 (dùng có giám sát)** cho kiểm cấu trúc từ bản trích xuất.
Điều kiện: 3 lần dùng thật đầu tiên rà tay báo cáo + checklist render,
không dùng làm bằng chứng chữ ký/nội dung, gặp BLOCK thì dừng hỏi nguồn.
