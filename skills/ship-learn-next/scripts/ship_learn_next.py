#!/usr/bin/env python3
"""Kế hoạch thực hành đo được: sản phẩm nhỏ + việc hằng ngày có metric/target/bằng chứng.
Đầu vào JSON khai tường minh; mục tiêu mơ hồ bị gắn cờ, không tự bịa thành tích."""
import argparse, json, sys

VAGUE = ("giỏi hơn", "tốt hơn", "nâng cao", "học thêm", "cải thiện", "thành thạo")
PHASES = [
    ("Nền tảng", "làm theo mẫu có sẵn", "bài tập hoàn thành", "ảnh/chụp kết quả hoặc file bài tập"),
    ("Tự làm", "tự làm không nhìn mẫu", "sản phẩm nhỏ chạy được", "link/file sản phẩm + ghi lỗi gặp"),
    ("Mở rộng", "thêm một tính năng/biến thể", "bản mở rộng hoàn thành", "so sánh trước/sau bằng số"),
    ("Chia sẻ", "viết tóm tắt và xin phản hồi", "bài tóm tắt + phản hồi nhận được", "bài viết + ít nhất 1 phản hồi ghi lại"),
]

def build(spec):
    errors, warnings = [], []
    goal = str(spec.get("goal", "")).strip()
    product = str(spec.get("product", "")).strip()
    minutes = spec.get("minutes_per_day")
    days = spec.get("days")
    if not goal:
        errors.append("Thiếu goal.")
    if not product:
        errors.append("Thiếu product (sản phẩm nhỏ đo được).")
    if not isinstance(minutes, int) or isinstance(minutes, bool) or not (5 <= minutes <= 480):
        errors.append("minutes_per_day phải là số nguyên 5–480.")
    if not isinstance(days, int) or isinstance(days, bool) or not (4 <= days <= 180):
        errors.append("days phải là số nguyên 4–180.")
    if goal and any(v in goal.lower() for v in VAGUE) and not product:
        warnings.append("Mục tiêu mơ hồ và chưa có sản phẩm đo được.")
    if errors:
        return {"errors": errors, "warnings": warnings}
    per_phase = max(1, days // len(PHASES))
    plan, day = [], 1
    for pi, (name, action, metric, evidence) in enumerate(PHASES):
        span = per_phase if pi < len(PHASES) - 1 else days - per_phase * (len(PHASES) - 1)
        for d in range(span):
            plan.append({"day": day, "phase": name,
                         "task": f"{minutes} phút: {action} hướng tới «{product}»",
                         "metric": metric, "target": 1, "evidence": evidence})
            day += 1
    checkpoints = [{"after_day": min(days, per_phase * (i + 1)), "phase": PHASES[i][0],
                    "check": f"Đếm {PHASES[i][2]}; chưa đạt thì lặp lại giai đoạn, không nhảy bước."}
                   for i in range(len(PHASES))]
    return {"goal": goal, "product": product, "minutes_per_day": minutes, "days": days,
            "total_minutes": minutes * days, "plan": plan, "checkpoints": checkpoints,
            "warnings": warnings,
            "feedback_loop": "Cuối mỗi giai đoạn: đo metric, ghi bằng chứng, quyết định lặp/tiến dựa trên số."}

def main(argv=None):
    p = argparse.ArgumentParser(description="Kế hoạch thực hành đo được từ JSON khai báo.")
    p.add_argument("file")
    a = p.parse_args(argv)
    with open(a.file, encoding="utf-8") as f:
        result = build(json.load(f))
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 2 if "errors" in result else 0

if __name__ == "__main__":
    sys.exit(main())
