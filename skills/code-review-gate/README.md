# code-review-gate — cổng rà soát thay đổi mã

Trước khi hợp nhất một thay đổi mã, công cụ này đọc diff dạng text và bằng chứng test, rồi trả lời ngắn gọn: qua được chưa, phải sửa gì, còn điều kiện gì. Nếu thay đổi chứa quyết định kiến trúc, công cụ soạn thêm khung bản ghi quyết định (ADR) để người quyết định điền.

## Dùng thử trong 2 phút (dữ liệu giả)

```bash
python3 code_review_gate.py examples/diff-sach.diff --tests examples/bang-chung-test.txt
python3 code_review_gate.py examples/diff-rui-ro.diff --tests examples/bang-chung-test-hong.txt
```

Lần đầu cho kết luận ĐẠT; lần hai CHẶN vì dòng thêm chạy mã từ chuỗi và bằng chứng ghi test hỏng. Khoá trong ví dụ rủi ro là giá trị giả ghi rõ "FAKE" nên chỉ bị cảnh báo.

## Minh bạch quyền và dữ liệu

- Đọc: đúng file diff và file bằng chứng test bạn chỉ định (trần 2MB / 256KB).
- Ghi: chỉ khi bạn yêu cầu, sang file mới; không ghi đè file đầu vào hay file đã có.
- Không mạng, không chạy lệnh, không cài hook, không hợp nhất mã, không sửa mã.
- Giá trị trông giống bí mật không được chép vào báo cáo.

## Giới hạn

Công cụ rà soát text bằng mẫu dấu hiệu, không hiểu logic nghiệp vụ và không tự chạy test. "ĐẠT" nghĩa là không thấy vấn đề theo các kiểm tra này, không bảo đảm mã đúng. Người duyệt hợp nhất vẫn phải đọc thay đổi, nhất là vùng nhạy cảm công cụ đã nêu.

## Nguồn và giấy phép

Ý tưởng gốc từ skill `code-review-gate` của kyy-logs, giấy phép MIT. Bản này viết mới hoàn toàn, không chép mã gốc.
