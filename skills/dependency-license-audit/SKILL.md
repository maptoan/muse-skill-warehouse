---
name: dependency-license-audit
description: Liệt kê dependency/license/cảnh báo từ lockfile local (package-lock/requirements), không cài, không network tra lỗ hổng.
kho_dich: Cả 2
trang_thai: A2-SUPERVISED (uses 0/3)
---

# dependency-license-audit

## Cổng an toàn (đọc trước khi dùng)
- Chỉ đọc lockfile local; KHÔNG cài thêm gói, KHÔNG network, KHÔNG tra lỗ hổng trực tuyến (`vuln=not_checked_offline` ghi rõ).
- License không rõ trong lockfile → cờ kiểm tay, không tự suy từ tên gói.
- Copyleft mạnh (GPL/AGPL) chỉ gắn cờ rà pháp lý, skill không kết luận được phép/cấm dùng.
- Chỉ dữ liệu local đã khai báo nguồn; không network, không credential, không cài thêm gói.
- Dữ liệu giả/khử nhạy cảm cho 3 lần dùng thật đầu (A2-SUPERVISED, uses 0/3, rà tay từng lần; lỗi thật → rollback: usable=no, gỡ thư mục, báo chủ kho).
- Mọi side-effect (sửa/xóa/gửi/đổi tên/chạy migration/cài gói) cần duyệt riêng ngoài skill này; skill chỉ báo cáo/đề xuất.

## Quy trình
1. Nhận `package-lock.json` (v1/v2/v3) hoặc `requirements.txt`.
2. Chạy `python3 scripts/deps.py <lockfile>`.
3. Rà summary + cờ: unknown/copyleft/chưa ghim/nguồn git-url/trùng phiên bản.
4. Cần tra lỗ hổng/license gốc → việc riêng có duyệt egress, ngoài skill.

## Giới hạn
- requirements.txt thường không chứa license → phần lớn `unknown`, đúng bản chất, không phải lỗi.
- Biểu thức SPDX phức tạp chỉ xử lý OR/AND đơn giản.
- Kết quả là hỗ trợ rà soát, không thay phán đoán chuyên môn; số liệu thiếu nguồn/ngày phải gắn cờ, không tự điền.
- Clean-room: chỉ lấy chức năng trừu tượng từ kế hoạch build theo lô (24/12/2026); không chép biểu đạt/code/hook/script của bản gốc bị loại, không fetch-main/marketplace/installer.

## Kiểm chứng
Chạy `python3 -m unittest discover -s tests -v` và `python3 tests/mutation_check.py` trong thư mục skill; đạt khi toàn bộ test xanh và mutation bị bắt hết.
