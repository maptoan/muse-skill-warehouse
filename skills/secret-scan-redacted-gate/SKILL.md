---
name: secret-scan-redacted-gate
description: Quét secret trong file/diff chỉ định và chặn cổng khi có phát hiện — chỉ báo vị trí, loại, đuôi đã che, không bao giờ in giá trị. Offline, stdlib.
---

# Cổng quét secret (che giá trị)

Kho đích: Cả 2 (bản generic). Clean-room: viết mới từ chức năng trừu tượng, không chép code/biểu đạt gốc. Trạng thái đề xuất A2-SUPERVISED (uses 0/3, 3 lần dùng thật đầu rà tay, lỗi thật thì rollback).

## Cổng an toàn bắt buộc

- Chỉ quét **file/diff được chỉ định tường minh**; không đệ quy thư mục, không đi theo symlink, bỏ qua file nhị phân và file >2MB (ghi chú rõ trong output).
- Output chỉ gồm đường dẫn, dòng, cột, loại, độ dài và đuôi che `****` + tối đa 2 ký tự cuối. **0 giá trị secret trong output** là cổng cứng — kiểm bằng test đối kháng.
- Không mạng, không credential, không gửi nội dung đi đâu, không tự sửa/xoá/rotate secret. Phát hiện thật: dừng, báo vị trí, người dùng tự rotate + gỡ khỏi lịch sử theo quy trình riêng; không chép giá trị vào báo cáo/chat.
- Không quét file credential thật của dự án khác; chỉ quét bản sao/diff của phạm vi đang xét. Mẫu trong test đều là chuỗi giả chứa FAKE.

## Quy trình

1. Quét file: `python3 scripts/secret_scan.py <file1> <file2>`; quét diff: `python3 scripts/secret_scan.py --diff <file.diff>` (chỉ dòng thêm `+`, vị trí theo file đích).
2. Đọc `gate`: PASS (exit 0) hoặc FAIL (exit 1, có phát hiện). Notes liệt kê file bị bỏ qua và lý do — file bỏ qua không tính là đã quét sạch.
3. Mẫu bắt: tiêu đề khoá riêng, AWS/Google/GitHub/GitLab/Slack/Stripe/OpenAI-style, JWT, Bearer, credential trong URL, gán `api_key/secret/token/password/...=giá trị`. Placeholder (`changeme`, `your-...`, `${VAR}`, tham chiếu env) được bỏ qua.
4. FAIL: xác định chủ sở hữu secret theo vị trí, rotate trước, gỡ khỏi file/lịch sử, quét lại tới PASS; ghi biên bản chỉ vị trí + loại.

## Giới hạn

- Heuristic theo mẫu đã biết: secret định dạng lạ, bị tách dòng/mã hoá có thể sót; PASS không phải bảo đảm tuyệt đối.
- Báo động giả có thể xảy ra với chuỗi giống mẫu trong tài liệu/test; xử lý bằng cách đổi sang placeholder rõ ràng, không nới mẫu mù quáng.
- Không thay công cụ quét chuyên dụng của nền tảng lưu trữ; dùng làm cổng local trước commit/chia sẻ.
