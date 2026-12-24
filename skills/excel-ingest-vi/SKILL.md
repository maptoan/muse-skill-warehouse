---
name: excel-ingest-vi
description: Đọc, kiểm tra và xuất bảng Excel cho hồ sơ pháp lý/tài chính Việt Nam, với cổng an toàn chống macro, external link và formula injection.
---

# Excel ingest Việt Nam

Nguồn ý tưởng: `excel-pro` trong awesome-muse-skills (MIT), viết lại và bổ sung cổng an toàn của người dùng. Bản trial, chưa bật dùng thật.

## Cổng an toàn bắt buộc

- Chỉ nhận `.xlsx`, trần cứng: file ≤20MB, giải nén ≤200MB, tỉ lệ nén ≤100, ≤200 entry, ≤50 sheet, ≤200.000 dòng/sheet. Từ chối `.xlsm`, macro, externalLinks, OLE embedding, data connection, ActiveX, sheet very-hidden, defined name trỏ ngoài, XML entity, file mã hoá. Parser: openpyxl 3.1.2 read-only, không network.
- Đọc read-only/streaming khi file lớn, không network, timeout và trần bộ nhớ rõ ràng.
- Không recalc external link. Formula chỉ đọc cached value kèm cảnh báo stale, hoặc tính lại bằng code và ghi rõ chính sách đã chọn.
- Khi ghi ô text bắt đầu bằng `=`, `+`, `-`, `@` kể cả sau tab/CR, hoặc DDE/HYPERLINK: escape chống formula injection. Tiền làm tròn 0 chữ số thập phân với VNĐ trừ khi việc yêu cầu khác, ghi rõ.
- Không sửa lặng dữ liệu gốc; mọi chuẩn hoá đều báo dòng/cột, giá trị gốc, giá trị sau chuẩn hoá.

## Quy trình

1. Xác định sheet dữ liệu theo nội dung, không giả định sheet đầu/dòng 1. Bỏ qua cover sheet, title row, merged header nhiều tầng một cách tường minh.
2. Chuẩn hoá tên cột, ép kiểu với lỗi từng dòng: số lưu dạng text, ngày dạng chuỗi, locale Việt Nam `1.234,56`, date epoch.
3. Tiền không dùng raw float; làm tròn tường minh, tổng đối chiếu độc lập.
4. Kiểm merged cells trong vùng dữ liệu, external link, formula cached stale/vắng mặt.
5. Xuất báo cáo: bảng sạch + danh sách lỗi dòng/cột. Round-trip: ghi rồi đọc lại, assert dữ liệu khớp.

## Điều kiện bật 17/12/2026

người dùng duyệt bật có điều kiện giám sát: 3 file thật đầu tiên đã khử nhạy cảm, rà tay đầu ra, lỗi thì rollback skill. Chưa dùng không giám sát với hồ sơ pháp lý thật.


---
Attribution: adapt/viết lại từ awesome-muse-skills (aicodedecode/awesome-muse-skills), commit 0101241a67839a482b38435fa5eb420551de5859, giấy phép MIT. Toàn văn MIT: https://opensource.org/license/mit — giữ thông báo bản quyền và giấy phép khi phân phối lại phần adapt.
