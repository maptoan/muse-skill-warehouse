---
name: invoice-organizer
description: Trích hóa đơn từ text/CSV khai báo, đề xuất tên file + phân loại kỳ, duyệt trước khi đổi tên.
kho_dich: Chung
trang_thai: A2-SUPERVISED (uses 0/3)
---

# invoice-organizer

## Cổng an toàn (đọc trước khi dùng)
- TUYỆT ĐỐI không tự rename/di chuyển/xóa file; đầu ra chỉ là đề xuất (`PROPOSAL_ONLY`, `needs_approval_before_rename=true`).
- Không OCR/gửi hóa đơn ra ngoài trong skill này; đầu vào là text/CSV người dùng đã khai báo.
- Chỉ dữ liệu local đã khai báo nguồn; không network, không credential, không cài thêm gói.
- Dữ liệu giả/khử nhạy cảm cho 3 lần dùng thật đầu (A2-SUPERVISED, uses 0/3, rà tay từng lần; lỗi thật → rollback: usable=no, gỡ thư mục, báo chủ kho).
- Mọi side-effect (sửa/xóa/gửi/đổi tên/chạy migration/cài gói) cần duyệt riêng ngoài skill này; skill chỉ báo cáo/đề xuất.

## Quy trình
1. Nhận text/CSV hóa đơn đã khử nhạy cảm khi cần.
2. Chạy `python3 scripts/invoice.py <file>`.
3. Rà cờ thiếu ngày/tiền/nhà cung cấp + trùng lặp nghi vấn.
4. Trình bảng đề xuất tên/phân loại; người dùng duyệt từng dòng mới được đổi tên bằng công cụ riêng ngoài skill.

## Giới hạn
- Regex trích xuất có thể sai với mẫu lạ; số tiền/ngày luôn đối chiếu bản gốc.
- Phân loại theo từ khóa, không phải hạch toán kế toán.
- Kết quả là hỗ trợ rà soát, không thay phán đoán chuyên môn; số liệu thiếu nguồn/ngày phải gắn cờ, không tự điền.
- Clean-room: chỉ lấy chức năng trừu tượng từ kế hoạch build theo lô (24/12/2026); không chép biểu đạt/code/hook/script của bản gốc bị loại, không fetch-main/marketplace/installer.

## Kiểm chứng
Chạy `python3 -m unittest discover -s tests -v` và `python3 tests/mutation_check.py` trong thư mục skill; đạt khi toàn bộ test xanh và mutation bị bắt hết.
