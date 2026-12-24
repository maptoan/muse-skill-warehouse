---
name: spreadsheet-audit
description: Kiểm sai lệch nghiệp vụ bảng tính CSV/XLSX tiếng Việt, offline và chỉ đọc — đối soát tổng với chi tiết, trùng mã/dòng, ngày sai/trộn định dạng, số tiền định dạng VN, số bất thường. Phân biệt lỗi chắc chắn với bất thường cần người xem lại. Không chạy macro, không mở link ngoài, không sửa file gốc.
---

# Kiểm bảng tính (spreadsheet-audit)

Trạng thái A2-SUPERVISED (24/12/2026): 3 lần dùng thật đầu tiên khử nhạy cảm + rà tay đầu ra, lỗi rollback; trial giả không tính lần dùng thật. Rebuild clean-room chỉ từ chức năng trừu tượng, không chép biểu đạt/script gốc.

## Dùng khi nào
- Cuối ngày/cuối tháng đối soát sổ bán hàng, thu chi, công nợ xuất từ phần mềm
  hoặc ghi tay: tổng có khớp chi tiết không, có nhập đúp không, ngày/số tiền
  có dòng nào sai định dạng không.
- Trước khi gửi bảng cho kế toán/đối tác: rà nhanh lỗi cơ học.

## Không dùng để
- Kết luận gian lận hay đúng/sai nghiệp vụ: «bất thường» chỉ là lệch mặt bằng,
  đơn lớn thật cũng bị gắn cờ. Người phụ trách đối chiếu chứng từ.
- Sửa file: công cụ chỉ đọc và báo cáo, không tự sửa/xoá dòng nào.
- Kiểm file có mật khẩu, file .xls cũ (lưu lại thành .xlsx/.csv trước),
  hoặc tính lại công thức (chỉ dùng giá trị đệm sẵn trong file).

## Cách làm
1. Chạy script với file cần kiểm (offline, chỉ đọc đúng file đó):
   `python3 scripts/spreadsheet_audit.py --input <file.xlsx|csv> --out <bao-cao.md>`
   Bỏ `--out` thì in ra màn hình. Script từ chối ghi đè file đã có và từ chối
   ghi trùng file gốc.
2. Tuỳ chọn khi tự nhận diện cột chưa đúng hoặc muốn khoanh kỳ:
   `--amount-col "Số tiền" --date-col "Ngày" --id-col "Mã giao dịch"
    --sheet "Tên sheet" --from 2026-11-01 --to 2026-11-30`
3. Đọc báo cáo theo hai phần: **Lỗi** (kiểm chứng được: trùng mã/dòng, lệch
   tổng, ngày/số tiền không đọc được, thiếu mã/ngày/số tiền) xử lý trước;
   **Bất thường cần xem lại** (số tiền lệch xa mặt bằng, âm, bằng 0, ngày tương
   lai/ngoài kỳ, trộn định dạng ngày/số) đối chiếu chứng từ rồi mới kết luận.
4. Sửa ở file nguồn bằng tay/phần mềm gốc, xuất lại và chạy kiểm lại.
   `--fail-on-error` trả mã thoát 1 nếu còn lỗi (cho tự động hoá).

## Script kiểm gì
- Đối soát dòng «Tổng/Tổng cộng/Total» (nhãn ở 2 cột đầu) với tổng chi tiết,
  báo số tiền lệch; dòng thiếu/không đọc được số tiền được nêu riêng.
- Trùng mã giao dịch/chứng từ, trùng nguyên văn cả dòng, thiếu mã.
- Số tiền kiểu VN: `1.234.567`, `1.234.567,89`, `(1.234.000)` âm,
  `1.234.000 đ`, cả kiểu Anh `1,234,567.89`. Cột trộn hai cách viết khiến số
  dạng `1.234` mơ hồ thì gắn cờ một lần cho cả cột. Cột thuần VN không bị
  gắn cờ nhiễu.
- Ngày `dd/mm/yyyy` (ưu tiên kiểu VN), ISO và vài biến thể; ngày không tồn tại
  (31/02), trộn định dạng, ngày tương lai, ngoài kỳ kiểm tra.
- Bất thường thống kê theo khoảng tứ phân vị (ngưỡng xa 3×IQR để ít báo nhầm,
  chỉ khi cột có từ 8 số trở lên).
- An toàn file: macro VBA và liên kết ngoài trong XLSX bị gắn cờ, không chạy/
  không mở; ô công thức ghi nhận số lượng, dùng giá trị đệm; ô bắt đầu như
  công thức chèn (formula injection) và văn bản giống chỉ dẫn ẩn cho AI bị
  gắn cờ, coi là chữ thường.

## An toàn
- Chỉ đọc đúng 1 file người dùng chỉ định (trần 10 MiB, 50.000 dòng, 200 cột;
  XLSX có trần số thành phần và dung lượng giải nén chống zip-bomb, chặn XML
  chứa DOCTYPE). Chỉ ghi báo cáo tới nơi người dùng chọn, không ghi đè.
  Không mạng, không mật khẩu/khoá, không quét thư mục, không xoá gì.
- XLSX đọc bằng thư viện chuẩn (zip + XML): không macro, không link ngoài,
  không tính công thức. Ngày trong XLSX suy từ định dạng ô; ô ngày không có
  định dạng ngày sẽ hiện số serial và bị báo không đọc được — đó là dấu hiệu
  file nguồn nên chuẩn hoá.
- Mã thoát: 0 = chạy xong, 1 = còn lỗi (khi bật `--fail-on-error`),
  2 = đầu vào/đầu ra không hợp lệ.

## Giới hạn, nói thẳng
- Tự nhận diện cột theo tên tiếng Việt/Anh phổ biến; tên lạ thì chỉ định bằng
  cờ `--*-col`. Cột «Mã sản phẩm» cố ý không tự coi là mã giao dịch.
- Số dòng trong báo cáo là số thứ tự bản ghi + 1 (dòng tiêu đề là dòng 1);
  ô chứa xuống dòng trong CSV có thể làm lệch so với số dòng vật lý.
- Không hiểu nghiệp vụ riêng (chiết khấu, thuế, huỷ đơn hợp lệ…): bất thường
  có thể hoàn toàn đúng. Không thay kế toán đối chiếu chứng từ gốc.
