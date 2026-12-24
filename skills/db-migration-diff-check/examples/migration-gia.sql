-- migration gia lap
ALTER TABLE don_hang ADD COLUMN ghi_chu TEXT;
CREATE INDEX CONCURRENTLY idx_don_hang_ngay ON don_hang(ngay);
-- down: ALTER TABLE don_hang DROP COLUMN ghi_chu;
