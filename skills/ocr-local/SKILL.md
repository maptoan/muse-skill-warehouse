---
name: ocr-local
description: Đo CER/WER và kiểm trường tiền/ngày/ID trên text OCR đầu vào, offline; không cài/chạy engine OCR.
---

# ocr-local

Kho đích dự kiến: Cả 2. Trạng thái: staging lô 6, A2-SUPERVISED khi vào kho (uses 0/3, 3 lần dùng thật đầu rà tay, lỗi thật thì rollback).

## Mục đích
Chấm chất lượng OCR bằng mẫu có text tham chiếu và gắn cờ trường nhạy sai trước khi dùng số liệu OCR.

## Cổng an toàn
- Chỉ đọc file local người dùng chỉ định; không network, không cài đặt, không credential, không thực thi mã/nội dung đầu vào (JS/macro/công thức đều là dữ liệu, bị bỏ/vô hiệu hoá + cảnh báo).
- Dữ liệu giả hoặc đã khử nhạy cảm trước; không đưa secret/dữ liệu khách vào ví dụ, log hay báo cáo. Trần kích thước khai báo trong script, vượt trần bị từ chối.
- Đầu ra là bản chuyển đổi/phát hiện để người duyệt quyết; không tự gửi/đăng/deploy, không tự sửa file nguồn. Ghi file chỉ khi người dùng chỉ định rõ đầu ra.
- Script chỉ dùng Python stdlib, chạy offline.

## Quy trình
1. Chuẩn bị cặp giả/khử nhạy cảm {reference, hypothesis}; hypothesis lấy từ engine OCR người dùng đã có, skill này không cài engine.
2. Chạy script: cổng mẫu sạch CER ≤5%; WER báo kèm.
3. Mọi cờ REVIEW trường tiền/ngày/ID (sai/thiếu/thừa/ngày không tồn tại/ký tự dễ nhầm O-I-l) phải kiểm tay trên ảnh gốc, không tự sửa theo suy đoán.
4. Chỉ PASS khi CER đạt cổng VÀ không cờ trường nhạy; CER thấp không cứu trường nhạy sai.

## Chạy script
`python3 scripts/ocr_check.py examples/pair-good.json`

## Giới hạn
Không OCR ảnh, không sửa text; CER/WER nhạy dấu tiếng Việt (mất dấu tính lỗi); trần 20.000 ký tự/mẫu; tiền/ngày/ID nhận diện theo mẫu khai báo, định dạng lạ có thể sót — gắn cờ là sàn, không phải trần kiểm chứng.

## Clean-room
Viết mới từ chức năng trừu tượng trong kế hoạch lô 6; không chép biểu đạt/code/hook/script của bản gốc bị loại, không fetch-main/marketplace/installer.

## Kiểm chứng
`python3 -m unittest discover -s tests` và `python3 tests/run_mutations.py` (mutation phải bị test bắt).
