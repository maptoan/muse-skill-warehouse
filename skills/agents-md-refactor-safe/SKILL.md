---
name: agents-md-refactor-safe
description: Rà và đề xuất refactor AGENTS.md dài, tìm mâu thuẫn và tách progressive disclosure, không tự xóa rule đứng.
---

# Refactor AGENTS.md an toàn

Nguồn ý tưởng: `agent-md-refactor` trong awesome-muse-skills (MIT), viết lại. Bật có điều kiện giám sát theo panel 5 ngày 17/12/2026.

## Cổng cứng

- Chỉ đề xuất diff, không tự áp thay đổi vào AGENTS.md/memory. người dùng duyệt trước khi áp.
- Không xóa, không viết lại làm yếu rule đứng/quyết định của người dùng. Giữ nguyên văn quyết định, ngày tháng, phạm vi.
- Mâu thuẫn giữa rule: liệt kê cả hai, đề xuất rule mới hơn thắng, không tự phân xử lặng.

## Quy trình

1. Kiểm kê rule theo chủ đề, đánh dấu trùng lặp/mâu thuẫn/hết hạn.
2. Đề xuất root tối thiểu + file chủ đề progressive disclosure, mỗi rule một nhà duy nhất.
3. Diff kèm lý do từng thay đổi, kiểm tra không mất rule bằng đối chiếu danh sách trước/sau.


---
Attribution: adapt/viết lại từ awesome-muse-skills (aicodedecode/awesome-muse-skills), commit 0101241a67839a482b38435fa5eb420551de5859, giấy phép MIT. Toàn văn MIT: https://opensource.org/license/mit — giữ thông báo bản quyền và giấy phép khi phân phối lại phần adapt.
