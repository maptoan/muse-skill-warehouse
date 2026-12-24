---
name: citation-provenance-check
description: Đối chiếu trích dẫn nguyên văn và số liệu về nguồn khai báo; đánh dấu MISMATCH/UNTRACEABLE/UNVERIFIABLE.
---

# citation-provenance-check

Kho đích dự kiến: Cả 2. Trạng thái: staging lô 6, A2-SUPERVISED khi vào kho (uses 0/3, 3 lần dùng thật đầu rà tay, lỗi thật thì rollback).

## Mục đích
Bắt khẳng định không truy được về nguồn trước khi đưa vào văn bản/báo cáo.

## Cổng an toàn
- Chỉ đọc file local người dùng chỉ định; không network, không cài đặt, không credential, không thực thi mã/nội dung đầu vào (JS/macro/công thức đều là dữ liệu, bị bỏ/vô hiệu hoá + cảnh báo).
- Dữ liệu giả hoặc đã khử nhạy cảm trước; không đưa secret/dữ liệu khách vào ví dụ, log hay báo cáo. Trần kích thước khai báo trong script, vượt trần bị từ chối.
- Đầu ra là bản chuyển đổi/phát hiện để người duyệt quyết; không tự gửi/đăng/deploy, không tự sửa file nguồn. Ghi file chỉ khi người dùng chỉ định rõ đầu ra.
- Script chỉ dùng Python stdlib, chạy offline.

## Quy trình
1. Khai báo sources[{id,locator,text,sha256?}] và claims[{id,text,citation_ids,quote?}] bằng dữ liệu giả/khử nhạy cảm khi trial.
2. Chạy script: VERIFIED chỉ khi trích nguyên văn tìm thấy trong text nguồn và mọi số trong claim có trong nguồn trích.
3. MISMATCH/UNTRACEABLE phải sửa claim hoặc bổ sung nguồn thật; UNVERIFIABLE (nguồn không cấp text) phải cấp text/locator kiểm được, không nâng thành VERIFIED bằng niềm tin.
4. Không bao giờ bịa nguồn/trang/số để lấp UNTRACEABLE.

## Chạy script
`python3 scripts/citation_check.py examples/check.json`

## Giới hạn
Chỉ đối chiếu với text nguồn được cấp, không kiểm nguồn có thật ngoài đời, không hiểu diễn giải (paraphrase đúng ý nhưng khác chữ/số vẫn bị gắn cờ để người duyệt); số nhận diện theo mẫu, năm cũng bị kiểm. Trần 1.000 nguồn/5.000 claim.

## Clean-room
Viết mới từ chức năng trừu tượng trong kế hoạch lô 6; không chép biểu đạt/code/hook/script của bản gốc bị loại, không fetch-main/marketplace/installer.

## Kiểm chứng
`python3 -m unittest discover -s tests` và `python3 tests/run_mutations.py` (mutation phải bị test bắt).
