---
name: frontend-qa-checklist
description: Rà QA frontend cho dự án mẫu/artifact, truy vết click-path và kiểm tra mobile web trên máy thật.
---

# QA frontend: click-path + mobile

Nguồn ý tưởng: `click-path-audit` + `mobile-native` trong awesome-muse-skills (MIT), gộp và viết lại. Bật có điều kiện giám sát theo panel 5 ngày 17/12/2026: 3 lần dùng thật đầu tiên rà tay đầu ra, lỗi thì rollback.

## Click-path audit

- Với mỗi nút/điều khiển quan trọng: trace handler → state write → effect → reset/cleanup, kiểm race và handler tự triệt tiêu.
- Kiểm double-click, submit lặp, trạng thái loading/disabled, lỗi mạng giữa chừng, quay lại/refresh giữa luồng.
- Dialog: focus trap, Escape, aria-modal, đóng mở lặp không rò listener.

## Mobile web

- Hover dính trên cảm ứng, `100dvh` thay `100vh`, input font-size tránh zoom iOS, safe-area inset, tap delay, vùng chạm tối thiểu.
- Test trên máy thật hoặc viewport thật của người dùng, không chỉ desktop resize.
- Kiểm bàn phím ảo che input/nút gửi, xoay màn hình, font tiếng Việt không vỡ dòng.


---
Attribution: adapt/viết lại từ awesome-muse-skills (aicodedecode/awesome-muse-skills), commit 0101241a67839a482b38435fa5eb420551de5859, giấy phép MIT. Toàn văn MIT: https://opensource.org/license/mit — giữ thông báo bản quyền và giấy phép khi phân phối lại phần adapt.
