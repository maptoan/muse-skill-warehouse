# Báo cáo build skill 9 lô — hoàn tất 24/12/2026

Lệnh chủ kho 19:47 24/12/2026: kế hoạch qua panel 2 vòng thì triển khai luôn, làm liên tục.
Kế hoạch: `ke-hoach-build-skill-theo-lo.md` (9 lô/48 skill). Lô 1 xong trước đó 8/8; báo cáo này chốt lô 2–9 (40 skill) + tổng 9 lô.

## Kết quả từng lô

Mỗi lô: panel 2 vòng (vòng 1 rủi ro + tối ưu, vòng 2 phân xử, biên bản `build-lo<N>/PANEL-lo<N>.md`), clean-room tự viết tiếng Việt + script Python stdlib local-first, trial dữ liệu giả + đối kháng, mutation logic chính. Đạt → A2-SUPERVISED uses 0/3, hạn 2027-03-24, nhập kho đích + kho chính/custom-skills, cập nhật registry/trigger index/CHANGELOG, `kho_check.py` exit 0, commit + push GitHub cả 2 repo.

| Lô | Skill đạt | Test | Mutation | Ghi chú |
|---|---:|---:|---:|---|
| 1 Pháp lý/agent/cli/dịch/PDF/tài chính | 8/8 | — | 44/44 | Xong trước, push cùng kế hoạch |
| 2 Pháp lý/IP | 5/5 | 113/113 | 15/15 | legal-response, contract-risk-vn, docx-redline-compare, patent-figure-check, trademark-search-report-check |
| 3 Agent/prompt | 5/5 | 108 methods | 16/16 | git-guardrails BLOCK 37/37 mẫu cấm; eval-harness-local, context-budget, prompt-registry-local, task-observer |
| 4 Hạ tầng/security | 5/5 | 130/130 ca cài sẵn | 20/20 | docker-audit, linux-runbook, incident-response, ci-cd-an-toan (mở C-LOCKED → A2), api-security-test-plan |
| 5 API/frontend/test | 5/5 | 131/131 | 15/15 | api-design, openapi-lint, frontend-testing, accessibility-audit, pict-test-designer |
| 6 Tài liệu/OCR/tìm kiếm | 5/5 | 118/118 | 15/15 | markitdown-local, presentation-builder (PPTX thật, LibreOffice mở được), ocr-local, document-search-local, citation-provenance-check |
| 7 Dữ liệu/tài chính/DB | 5/5 | 112/112 | 15/15 | anomaly-csv, invoice-organizer, stock-analysis-vn (0 khuyến nghị mua/bán, app thắng web), dependency-license-audit, db-migration-diff-check |
| 8 Năng suất/họp/học | 5/5 | 110/110 | 15/15 | call-summary, meeting-action-tracker, learn-from-materials, ship-learn-next, gemini-cli-orchestration |
| 9 Thiết bị/media/log | 5/5 | 134/134 | 15/15 | android-device-test, secret-scan-redacted-gate, log-triage-local, media-metadata-privacy, epub-qa-check |
| **Tổng 9 lô** | **48/48** |  |  | 0 skill hạ ưu tiên, 0 skill bị park |

## Số cuối (kho_check.py exit 0, 24/12/2026)

- Kho chính: 146 registry, **139 usable** (A1-READY 48, B-AMEND 23, A2-SUPERVISED 68; C-LOCKED 3, X-DO-NOT-USE 4), hash khớp 146/146, trigger index fresh.
- Kho riêng: **139 usable** (full-skill 81, reference-card 58); ứng viên 24 rebuilt-a2 + 1 candidate.
- Kho chung: **105 usable** (full-skill 58, reference-card 47); ứng viên 23 rebuilt-a2 + 1 candidate; quét secret/tên riêng/đường dẫn máy 0 hit.
- Trước đợt: kho chính 107/99 usable, riêng 99, chung 81. Tăng usable: chính +40, riêng +40, chung +24.

## GitHub

- Riêng private: https://github.com/maptoan/muse-skill-warehouse-private — commit cuối `d30c71e`, kiểm API private=true.
- Chung public: https://github.com/maptoan/muse-skill-warehouse — commit cuối `3e17f61`, kiểm API private=false.
- Mỗi lô commit + push riêng cả 2 repo. Sự cố đã sửa: mẫu test giống secret (đổi FAKE), tên riêng trong bản chung (khử + cập nhật hash), `.gitignore` `*secret*` chặn thư mục `secret-scan-redacted-gate` (thêm ngoại lệ + force-add, kiểm remote có đủ file).

## Hàng chờ còn lại

- Ứng viên candidate còn 1 slug duy nhất cả 2 kho: `adr-writer` (đã gộp vào `code-review-gate`+ADR ở lô 1, giữ candidate ghi disposition gộp, không build riêng).
- C-LOCKED còn 3: `ocr-vi-local`, `nhiet-tam-contract-risk`, `document-ingest-rag-local` — chờ dữ kiện thật theo điều kiện đã ghi; `ci-cd-an-toan` đã mở thành A2 ở lô 4.
- 68 skill A2 uses 0/3: 3 lần dùng thật đầu khử nhạy cảm + rà tay từng skill, ghi uses bằng `tools/record_use.py`, lỗi rollback. Trial giả không tính uses thật.
- Hạn rà soát nhóm rebuild: 2027-03-24; hash lệch/hết hạn tự khóa tới khi rà lại.
