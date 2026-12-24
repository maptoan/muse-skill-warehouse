---
name: postgres-schema-vi
description: Thiết kế schema PostgreSQL cho dự án mẫu/dự án của người dùng, gồm pgvector, migration an toàn và ACL hồ sơ.
---

# Schema PostgreSQL

Nguồn ý tưởng: `postgres-schema-design` trong awesome-muse-skills (Apache-2.0), viết lại. Bật có điều kiện giám sát theo panel 5 ngày 17/12/2026.

## Nguyên tắc

- Normalize trước, denormalize có đo đạc. FK không tự có index, tạo index theo truy vấn thật.
- `TIMESTAMPTZ` cho thời gian, `NUMERIC` cho tiền, unique với NULL phải chủ đích, identity gap là bình thường.
- Hiểu MVCC/TOAST/autovacuum trước khi tối ưu; đo bằng EXPLAIN ANALYZE trên dữ liệu đại diện.
- pgvector: chọn chiều/metric/index theo corpus thật, đo recall trước khi chốt.
- Migration an toàn: tương thích ngược, backfill theo lô, không khóa bảng dài trên production.
- Hồ sơ pháp lý: ACL/RLS theo vụ việc, audit truy cập, xóa/thu hồi lan tới embedding/cache.
