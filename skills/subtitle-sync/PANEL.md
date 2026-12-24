# Panel rà soát nội bộ 2 vòng — subtitle-sync

## Vòng 1

Vai rủi ro:
- Tự sửa rồi ghi đè bản gốc là mất bản chuẩn. Đã sửa: chỉ ghi file mới, test so byte file gốc trước/sau.
- Kéo dài hiển thị bừa sẽ lệch các câu sau. Đã sửa: không đổi điểm bắt đầu, kéo dài tối đa tới trước cue sau trừ khoảng cách tối thiểu.
- Khoảng lặng dài chưa chắc là lỗi (đoạn không thoại). Đã sửa: chỉ mức thông tin, có test khẳng định.
- Khối NOTE/STYLE của VTT và thẻ định dạng làm sai số đo. Đã sửa: bỏ qua khối, trừ thẻ khi đếm, có test.

Vai gợi ý tối ưu:
- Ngưỡng dòng/tốc độ đọc/khoảng lặng chỉnh được theo khán giả. Đã nhận (`--max-line`, `--max-cps`, `--silence`).
- Báo tốc độ đọc trung vị và cao nhất để thấy bức tranh chung. Đã nhận.

## Vòng 2 (phân xử + kiểm chứng)

- Trial dữ liệu giả bắt lỗi thật: bản đề xuất cắt chồng cue làm một cue còn 0,42 giây, tốc độ đọc tệ hơn trước. Đã sửa: chỉ cắt khi phần còn lại từ 0,8 giây, còn lại giữ nguyên và báo cáo cảnh báo; thêm test hai chiều.
- Mutation vòng đầu: 5/6 bị bắt; M5 (ghi đè) sống sót vì chặn hai lớp. Đã đổi mutation chạm lớp quyết định và thêm test ghi đè bản đề xuất cũ; chạy lại 6/6, hoàn nguyên so SHA-256.
- Bác đề xuất tự dịch chuyển điểm bắt đầu cue: dễ lệch thoại dây chuyền, để người sửa tay quyết.
- Kết luận: ĐẠT để dùng có giám sát; giới hạn không nghe thoại đã ghi trong README.
