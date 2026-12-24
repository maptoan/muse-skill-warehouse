---
name: accessibility-audit
description: Audit accessibility HTML tĩnh theo WCAG: alt, label, contrast khai báo, focus/tabindex, ARIA, heading, landmark.
---

# accessibility-audit

Kho đích dự kiến: Chung. Trạng thái: staging lô 5, A2-SUPERVISED khi vào kho (uses 0/3, 3 lần dùng thật đầu rà tay, lỗi thật thì rollback).

## Mục đích
Bắt lỗi accessibility cơ bản ngay trên HTML tĩnh trước khi kiểm thử trình duyệt/máy thật.

## Cổng an toàn
- Chỉ đọc file local người dùng chỉ định; không network, không cài đặt, không thực thi mã/nội dung đầu vào, không sửa file nguồn.
- Dữ liệu giả hoặc đã khử nhạy cảm trước; không đưa secret/dữ liệu khách vào ví dụ, log hay báo cáo. Thấy chuỗi giống secret thì dừng, chỉ báo vị trí đã che.
- Đầu ra là phát hiện/gợi ý để người duyệt quyết; không tự sửa code/spec/trang, không tự gửi/đăng/deploy.
- Script chỉ dùng Python stdlib, chạy offline.

## Quy trình
1. Chạy audit trên file HTML local; script parse tĩnh, không thực thi JS, không tải tài nguyên.
2. Sửa error: thiếu lang/title, img thiếu alt, control thiếu label, contrast khai báo dưới AA (4.5:1, chữ lớn 3:1), tabindex dương, outline:none, div onclick, role=button không focus được, heading nhảy cấp, id trùng, aria trỏ id không tồn tại, aria-hidden vẫn focus.
3. Rà warning: alt chung chung, <a> thiếu href, thiếu landmark, nút/link có thể thiếu tên truy cập.
4. Kiểm bổ sung bằng bàn phím + trình đọc màn hình trên bản chạy thật; audit tĩnh không thay bước này.

## Chạy script
`python3 scripts/a11y_audit.py examples/good.html`

## Giới hạn
Chỉ thấy HTML tĩnh + style inline khai báo: contrast từ CSS ngoài/class/biến var() không tính được, nội dung JS render không thấy, thứ tự focus thật và tên truy cập lồng sâu chỉ cảnh báo thô.

## Clean-room
Viết mới từ chức năng trừu tượng trong kế hoạch lô 5; không chép biểu đạt/code/hook/script của bản gốc bị loại, không fetch-main/marketplace/installer.

## Kiểm chứng
`python3 -m unittest discover -s tests` và `python3 tests/run_mutations.py` (mutation phải bị test bắt).
