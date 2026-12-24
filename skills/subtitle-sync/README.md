# subtitle-sync — kiểm tra phụ đề trên máy

Đọc một file phụ đề SRT hoặc VTT và chỉ ra chỗ người xem khó đọc: dòng quá dài, chữ chạy nhanh hơn mắt đọc, hai câu chồng lên nhau, khoảng lặng dài bất thường. Theo yêu cầu, công cụ ghi bản đề xuất sửa sang file mới; file gốc giữ nguyên.

## Dùng thử trong 2 phút (dữ liệu giả)

```bash
python3 subtitle_sync.py examples/phu-de-mau.srt --suggest-out de-xuat.srt
python3 subtitle_sync.py examples/phu-de-mau.vtt
```

Ví dụ SRT có sẵn lỗi chồng cue, dòng dài, tốc độ đọc nhanh và một khoảng lặng 6 giây. Ví dụ VTT sạch. Bản đề xuất ngắt dòng lại và kéo dài hiển thị ở chỗ còn chỗ; chỗ không sửa an toàn được thì báo cáo vẫn nêu để sửa tay.

## Minh bạch quyền và dữ liệu

- Đọc: đúng một file phụ đề bạn chỉ định, tối đa 2MB.
- Ghi: chỉ bản đề xuất, sang file mới bạn chọn; không ghi đè file gốc hay file đã có.
- Không mạng, không tải phụ đề, không đổi chữ trong bản đề xuất.

## Giới hạn

Công cụ đo theo ngưỡng ký tự/giây, không nghe được tiếng và không biết câu có khớp lời thoại thật không. Khoảng lặng dài có thể là đoạn không thoại bình thường. Luôn xem lại bản đề xuất cùng video trước khi dùng.
