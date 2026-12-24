#!/usr/bin/env python3
"""Benchmark: phiếu này vs checklist 3-2-1 phổ thông trên 12 tình huống giả cấy lỗi.
Checklist phổ thông chỉ kiểm: đủ 3 bản, 2 phương tiện, 1 ngoài nhà.
Đo lỗi cấy nào mỗi bên phát hiện. Không tuyên bố tỉ lệ khôi phục thật."""
import copy
import sys
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import backup_planner as bp
from test_backup_planner import BASE, TODAY


def checklist_321(ds):
    total = 1 + len(ds["copies"])
    media = {ds.get("original_medium", "may_tinh")} | {c["medium"] for c in ds["copies"]}
    offsite = any(c["location"] in ("ngoai_nha", "cloud") for c in ds["copies"])
    return total >= 3 and len(media) >= 2 and offsite


def scenario(mutator):
    d = copy.deepcopy(BASE)
    mutator(d)
    return d


SCENARIOS = [
    ("đủ chuẩn", lambda d: None, False),
    ("không bản sao", lambda d: d["datasets"][0].update(copies=[]), True),
    ("thiếu ngoài nhà", lambda d: [c.update(location="trong_nha") for c in d["datasets"][0]["copies"]], True),
    ("chưa khôi phục thử", lambda d: d["datasets"][0].update(last_restore_test=None), True),
    ("khôi phục thử quá hạn", lambda d: d["datasets"][0].update(last_restore_test="2026-01-01"), True),
    ("bản sao cũ 11 tháng", lambda d: [c.update(last_backup="2026-01-01") for c in d["datasets"][0]["copies"]], True),
    ("không người dự phòng", lambda d: d.update(deputy=""), True),
    ("dự phòng trùng phụ trách", lambda d: d.update(deputy="A"), True),
    ("không hướng dẫn khôi phục", lambda d: d["datasets"][0].update(restore_steps=[]), True),
    ("cloud chưa mã hoá", lambda d: d["datasets"][0]["copies"][1].update(encrypted=False), True),
    ("cùng một phương tiện", lambda d: (d["datasets"][0].update(original_medium="cloud"),
                                       [c.update(medium="cloud") for c in d["datasets"][0]["copies"]]), True),
    ("chưa ghi ai thử khôi phục", lambda d: d["datasets"][0].update(restore_test_by=""), True),
]


def main():
    ours = base = planted = 0
    for name, mut, has_fault in SCENARIOS:
        d = scenario(mut)
        decl = bp.validate(copy.deepcopy(d))
        report = bp.assess(decl, TODAY)
        our_flag = report["verdict"] != "SẴN SÀNG" or bool(report["results"][0]["warnings"])
        base_flag = not checklist_321(d["datasets"][0])
        if has_fault:
            planted += 1
            ours += our_flag
            base += base_flag
        print(f"{name}: phiếu={'bắt' if our_flag else 'trượt'} checklist321={'bắt' if base_flag else 'trượt'}"
              + ("" if has_fault else " (ca sạch, bắt = cảnh báo sai)"))
    print(f"Lỗi cấy phát hiện: phiếu {ours}/{planted}, checklist 3-2-1 {base}/{planted}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
