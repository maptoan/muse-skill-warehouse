#!/usr/bin/env python3
"""Phiếu sẵn sàng khôi phục — chỉ lập kế hoạch, không sao lưu/xoá/phục hồi.

Đọc một file khai báo JSON do người dùng tự khai và chỉ định, kiểm tra
3-2-1 / người phụ trách / khôi phục thử, ghi phiếu Markdown ra nơi
người dùng chọn. Không network, không credential, không quét thư mục.
Python stdlib only.
"""
import argparse
import json
import re
import sys
from datetime import date
from pathlib import Path

MAX_INPUT_BYTES = 256 * 1024
MAX_DATASETS = 100
MAX_COPIES = 20
MAX_STR = 500
MEDIA = {"may_tinh", "usb", "hdd_roi", "nas", "cloud", "the_nho", "dia_quang", "khac"}
LOCATIONS = {"trong_nha", "ngoai_nha", "cloud"}
IMPORTANCE = {"cao", "trung", "thap"}
SECRET_RE = re.compile(
    r"(password|passwd|mat[_ ]?khau|mật khẩu|token|api[_ ]?key|secret|private[_ ]?key"
    r"|AIza[0-9A-Za-z_-]{10,}|sk-[0-9A-Za-z]{10,}|ghp_[0-9A-Za-z]{10,})",
    re.IGNORECASE,
)


class DeclarationError(ValueError):
    pass


def _no_dup_keys(pairs):
    obj = {}
    for k, v in pairs:
        if k in obj:
            raise DeclarationError(f"Khoá JSON trùng: {k}")
        obj[k] = v
    return obj


def clean(value, field):
    """Chuỗi khai báo là dữ liệu: cắt trần, khử ký tự phá Markdown/HTML."""
    if not isinstance(value, str):
        raise DeclarationError(f"Trường {field} phải là chuỗi")
    if len(value) > MAX_STR:
        raise DeclarationError(f"Trường {field} dài quá {MAX_STR} ký tự")
    if SECRET_RE.search(value):
        return "[ĐÃ CHE: trường giống bí mật]"
    text = value.replace("\r", " ").replace("\n", " ")
    text = text.replace("|", "/").replace("`", "'").replace("<", "(").replace(">", ")")
    return text.strip()


def parse_date(value, field):
    if value is None or value == "":
        return None
    if not isinstance(value, str):
        raise DeclarationError(f"Trường {field} phải là ngày YYYY-MM-DD hoặc trống")
    try:
        return date.fromisoformat(value)
    except ValueError:
        raise DeclarationError(f"Trường {field} không đúng dạng YYYY-MM-DD: {value!r}")


def load_declaration(path):
    p = Path(path)
    if not p.is_file():
        raise DeclarationError(f"Không thấy file khai báo: {path}")
    if p.stat().st_size > MAX_INPUT_BYTES:
        raise DeclarationError(f"File khai báo vượt trần {MAX_INPUT_BYTES} byte")
    raw = p.read_bytes()
    try:
        data = json.loads(raw.decode("utf-8"),
                          object_pairs_hook=_no_dup_keys)
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise DeclarationError(f"JSON hỏng: {exc}")
    if not isinstance(data, dict):
        raise DeclarationError("Gốc khai báo phải là object JSON")
    return data


def scan_secrets(obj, trail=""):
    hits = []
    if isinstance(obj, dict):
        for k, v in obj.items():
            hits += scan_secrets(v, f"{trail}.{k}")
    elif isinstance(obj, list):
        for i, v in enumerate(obj):
            hits += scan_secrets(v, f"{trail}[{i}]")
    elif isinstance(obj, str) and SECRET_RE.search(obj):
        hits.append(trail.lstrip("."))
    return hits


ALLOWED_TOP = {"household", "owner", "deputy", "restore_test_interval_days",
               "backup_max_age_days", "datasets"}


def validate(data):
    unknown = set(data) - ALLOWED_TOP
    if unknown:
        raise DeclarationError(f"Trường lạ không thuộc schema: {sorted(unknown)}")
    out = {
        "household": clean(data.get("household", "Chưa đặt tên"), "household"),
        "owner": clean(data.get("owner", ""), "owner"),
        "deputy": clean(data.get("deputy", ""), "deputy"),
        "restore_test_interval_days": data.get("restore_test_interval_days", 90),
        "backup_max_age_days": data.get("backup_max_age_days", 35),
        "datasets": [],
    }
    for key in ("restore_test_interval_days", "backup_max_age_days"):
        v = out[key]
        if not isinstance(v, int) or isinstance(v, bool) or not (1 <= v <= 3650):
            raise DeclarationError(f"Trường {key} phải là số nguyên 1..3650")
    datasets = data.get("datasets")
    if not isinstance(datasets, list) or not datasets:
        raise DeclarationError("Trường datasets phải là danh sách không rỗng")
    if len(datasets) > MAX_DATASETS:
        raise DeclarationError(f"Quá {MAX_DATASETS} nhóm dữ liệu")
    for i, ds in enumerate(datasets):
        if not isinstance(ds, dict):
            raise DeclarationError(f"datasets[{i}] phải là object")
        importance = ds.get("importance", "trung")
        if importance not in IMPORTANCE:
            raise DeclarationError(f"datasets[{i}].importance phải thuộc {sorted(IMPORTANCE)}")
        copies_raw = ds.get("copies", [])
        if not isinstance(copies_raw, list) or len(copies_raw) > MAX_COPIES:
            raise DeclarationError(f"datasets[{i}].copies phải là danh sách tối đa {MAX_COPIES}")
        copies = []
        for j, c in enumerate(copies_raw):
            if not isinstance(c, dict):
                raise DeclarationError(f"datasets[{i}].copies[{j}] phải là object")
            medium = c.get("medium", "khac")
            location = c.get("location", "trong_nha")
            if medium not in MEDIA:
                raise DeclarationError(f"datasets[{i}].copies[{j}].medium không hợp lệ: {medium!r}")
            if location not in LOCATIONS:
                raise DeclarationError(f"datasets[{i}].copies[{j}].location không hợp lệ: {location!r}")
            copies.append({
                "medium": medium,
                "location": location,
                "where": clean(c.get("where", ""), f"datasets[{i}].copies[{j}].where"),
                "last_backup": parse_date(c.get("last_backup"), f"datasets[{i}].copies[{j}].last_backup"),
                "encrypted": bool(c.get("encrypted", False)),
            })
        steps_raw = ds.get("restore_steps", [])
        if not isinstance(steps_raw, list) or len(steps_raw) > 30:
            raise DeclarationError(f"datasets[{i}].restore_steps phải là danh sách tối đa 30 bước")
        out["datasets"].append({
            "name": clean(ds.get("name", f"Nhóm {i+1}"), f"datasets[{i}].name"),
            "importance": importance,
            "original_medium": ds.get("original_medium", "may_tinh")
                if ds.get("original_medium", "may_tinh") in MEDIA else "khac",
            "copies": copies,
            "restore_steps": [clean(s, f"datasets[{i}].restore_steps") for s in steps_raw],
            "last_restore_test": parse_date(ds.get("last_restore_test"), f"datasets[{i}].last_restore_test"),
            "restore_test_by": clean(ds.get("restore_test_by", ""), f"datasets[{i}].restore_test_by"),
        })
    return out


def assess_dataset(ds, decl, today):
    """Chấm một nhóm dữ liệu. Trả (điểm 0-100, danh sách (mức, cảnh báo))."""
    warnings = []
    copies = ds["copies"]
    total = 1 + len(copies)  # bản gốc + các bản sao
    media = {ds["original_medium"]} | {c["medium"] for c in copies}
    offsite = [c for c in copies if c["location"] in ("ngoai_nha", "cloud")]
    score = 0
    # 3 bản (25) + 2 phương tiện (15) + 1 ngoài nhà (20)
    if total >= 3:
        score += 25
    elif total == 2:
        score += 10
        warnings.append(("cao", "Mới có 2 bản (gốc + 1 sao), chưa đạt 3 bản của 3-2-1"))
    else:
        warnings.append(("nguy", "Chưa có bản sao nào"))
    if len(media) >= 2:
        score += 15
    else:
        warnings.append(("trung", "Mọi bản cùng một loại phương tiện, chưa đạt 2 loại của 3-2-1"))
    if offsite:
        score += 20
    else:
        level = "nguy" if ds["importance"] == "cao" else "cao"
        warnings.append((level, "Chưa có bản sao ngoài nhà/cloud, cháy/trộm/mất máy là mất hết"))
    # Độ tươi bản sao (15)
    dated = [c["last_backup"] for c in copies if c["last_backup"]]
    if dated:
        age = (today - max(dated)).days
        if age < 0:
            warnings.append(("trung", "Ngày sao lưu gần nhất nằm ở tương lai, kiểm tra lại khai báo"))
        elif age <= decl["backup_max_age_days"]:
            score += 15
        else:
            warnings.append(("cao", f"Bản sao mới nhất đã {age} ngày, quá ngưỡng {decl['backup_max_age_days']} ngày"))
    elif copies:
        warnings.append(("trung", "Chưa khai ngày sao lưu gần nhất"))
    # Khôi phục thử (15)
    test = ds["last_restore_test"]
    if test is None:
        warnings.append(("nguy", "Chưa từng khôi phục thử, chưa biết bản sao có dùng được không"))
    else:
        age = (today - test).days
        if age < 0:
            warnings.append(("trung", "Ngày khôi phục thử nằm ở tương lai, kiểm tra lại khai báo"))
        elif age <= decl["restore_test_interval_days"]:
            score += 15
        else:
            warnings.append(("cao", f"Khôi phục thử gần nhất đã {age} ngày, quá chu kỳ {decl['restore_test_interval_days']} ngày"))
        if not ds["restore_test_by"]:
            warnings.append(("trung", "Chưa ghi ai đã khôi phục thử"))
    # Hướng dẫn khôi phục (10)
    if len(ds["restore_steps"]) >= 2:
        score += 10
    elif ds["restore_steps"]:
        score += 5
        warnings.append(("trung", "Hướng dẫn khôi phục mới có 1 bước, người không chuyên khó làm theo"))
    else:
        warnings.append(("cao", "Chưa có hướng dẫn khôi phục từng bước"))
    # Điểm hỏng chung: nhiều bản sao cùng một nơi/tài khoản khai báo
    wheres = [c["where"].lower() for c in copies if c["where"]]
    if len(wheres) != len(set(wheres)):
        warnings.append(("cao", "Có bản sao khai cùng một nơi/tài khoản, mất nơi đó là mất nhiều bản cùng lúc"))
    # Mã hoá bản ngoài nhà/cloud
    for c in offsite:
        if not c["encrypted"]:
            warnings.append(("trung", f"Bản sao {c['medium']} ngoài nhà/cloud chưa khai mã hoá"))
            break
    return score, warnings


def assess(decl, today):
    results = []
    for ds in decl["datasets"]:
        score, warnings = assess_dataset(ds, decl, today)
        results.append({"dataset": ds, "score": score, "warnings": warnings})
    household_warnings = []
    if not decl["owner"]:
        household_warnings.append(("cao", "Chưa có người phụ trách sao lưu"))
    if not decl["deputy"]:
        household_warnings.append(("cao", "Chưa có người dự phòng, người phụ trách vắng là không ai lấy lại được dữ liệu"))
    elif decl["deputy"] == decl["owner"]:
        household_warnings.append(("cao", "Người dự phòng trùng người phụ trách"))
    # Cổng chặn điểm: nhóm quan trọng cao chưa ngoài nhà/chưa khôi phục thử
    # thì điểm nhóm tối đa 49, không để trung bình che nhóm yếu nhất.
    for r in results:
        ds = r["dataset"]
        offsite = any(c["location"] in ("ngoai_nha", "cloud") for c in ds["copies"])
        if ds["importance"] == "cao" and (not offsite or ds["last_restore_test"] is None):
            r["score"] = min(r["score"], 49)
    overall = round(sum(r["score"] for r in results) / len(results))
    if household_warnings:
        overall = max(0, overall - 10)
    if not decl["deputy"] or decl["deputy"] == decl["owner"]:
        overall = min(overall, 69)
    critical = any(level == "nguy" for r in results for level, _ in r["warnings"])
    if overall >= 85 and not critical and not household_warnings:
        verdict = "SẴN SÀNG"
    elif overall >= 60:
        verdict = "SẴN SÀNG MỘT PHẦN"
    else:
        verdict = "CHƯA SẴN SÀNG"
    return {"results": results, "household_warnings": household_warnings,
            "overall": overall, "verdict": verdict, "critical": critical}


MEDIUM_VI = {"may_tinh": "máy tính", "usb": "USB", "hdd_roi": "ổ cứng rời",
             "nas": "NAS", "cloud": "cloud", "the_nho": "thẻ nhớ",
             "dia_quang": "đĩa quang", "khac": "khác"}
LOCATION_VI = {"trong_nha": "trong nhà", "ngoai_nha": "ngoài nhà", "cloud": "cloud"}


def render(decl, report, today, secret_hits):
    lines = [
        f"# Phiếu sẵn sàng khôi phục — {decl['household']}",
        "",
        f"- Ngày lập phiếu: {today.isoformat()}",
        f"- Người phụ trách: {decl['owner'] or 'CHƯA CÓ'}",
        f"- Người dự phòng: {decl['deputy'] or 'CHƯA CÓ'}",
        f"- Chu kỳ khôi phục thử: {decl['restore_test_interval_days']} ngày",
        f"- **Kết luận theo khai báo tự khai, chưa kiểm chứng bản sao thật: {report['verdict']} ({report['overall']}/100)**",
        "",
    ]
    if secret_hits:
        lines += [
            "> CẢNH BÁO: khai báo chứa trường giống mật khẩu/khoá tại: "
            + ", ".join(secret_hits)
            + ". Không ghi mật khẩu/khoá vào file khai báo hay phiếu này; hãy xoá khỏi khai báo.",
            "",
        ]
    # Ba việc làm tiếp theo: nguy trước, cao sau, kèm tên nhóm dữ liệu
    order = {"nguy": 0, "cao": 1, "trung": 2}
    actions = [(order[level], f"{r['dataset']['name']}: {msg}")
               for r in report["results"] for level, msg in r["warnings"]]
    actions += [(order[level], msg) for level, msg in report["household_warnings"]]
    actions.sort(key=lambda x: x[0])
    if actions:
        lines.append("## Ba việc làm tiếp theo")
        for _, msg in actions[:3]:
            lines.append(f"- {msg}")
        lines.append("")
    lines += [
        "## Trang khẩn cấp (in dán nơi dễ thấy)",
        "",
        f"- Gọi đầu tiên: {decl['owner'] or 'CHƯA CÓ'}; không được thì gọi người dự phòng: {decl['deputy'] or 'CHƯA CÓ'}",
        "- Không xoá, không format, không cài lại máy trước khi lấy được bản sao.",
        "- Thứ tự: lấy lại tài khoản/mật khẩu, rồi thiết bị, rồi dữ liệu quan trọng nhất.",
        "",
    ]
    if report["household_warnings"]:
        lines.append("## Việc cần bổ sung cho cả nhà/văn phòng")
        for level, msg in report["household_warnings"]:
            lines.append(f"- [{level}] {msg}")
        lines.append("")
    for r in report["results"]:
        ds = r["dataset"]
        lines += [f"## {ds['name']} (quan trọng: {ds['importance']}) — {r['score']}/100", ""]
        lines.append(f"- Bản gốc: {MEDIUM_VI[ds['original_medium']]}")
        if ds["copies"]:
            for c in ds["copies"]:
                when = c["last_backup"].isoformat() if c["last_backup"] else "chưa khai ngày"
                enc = ", có mã hoá" if c["encrypted"] else ""
                where = f" tại {c['where']}" if c["where"] else ""
                lines.append(f"- Bản sao: {MEDIUM_VI[c['medium']]} ({LOCATION_VI[c['location']]}){where}, sao lưu gần nhất {when}{enc}")
        else:
            lines.append("- Bản sao: CHƯA CÓ")
        test = ds["last_restore_test"]
        lines.append("- Khôi phục thử gần nhất: " + (
            f"{test.isoformat()}" + (f" bởi {ds['restore_test_by']}" if ds["restore_test_by"] else "")
            if test else "CHƯA TỪNG"))
        if test:
            from datetime import timedelta
            due = test + timedelta(days=decl["restore_test_interval_days"])
            lines.append(f"- Hạn khôi phục thử lại: {due.isoformat()}" + (" (ĐÃ QUÁ HẠN)" if due < today else ""))
        if ds["restore_steps"]:
            lines.append("- Cách lấy lại dữ liệu:")
            for i, step in enumerate(ds["restore_steps"], 1):
                lines.append(f"  {i}. {step}")
        if r["warnings"]:
            lines.append("- Cần sửa:")
            for level, msg in r["warnings"]:
                lines.append(f"  - [{level}] {msg}")
        lines.append("")
    lines += [
        "## Minh bạch quyền và dữ liệu",
        "",
        "- Phiếu này chỉ lập kế hoạch từ khai báo tự khai. Công cụ không chạy sao lưu, không xoá, không phục hồi, không quét thư mục, không dùng mạng, không đọc mật khẩu/khoá.",
        "- Khai báo đúng tới đâu phiếu đúng tới đó. Hãy khôi phục thử một tệp thật theo chu kỳ đã ghi và cập nhật ngày thử.",
        "- Không ghi mật khẩu/khoá vào khai báo hay phiếu. Nơi cất mật khẩu ghi riêng, chỉ người phụ trách và dự phòng biết.",
        "",
    ]
    return "\n".join(lines)


def main(argv=None):
    ap = argparse.ArgumentParser(description="Sinh phiếu sẵn sàng khôi phục từ khai báo JSON")
    ap.add_argument("declaration", help="File khai báo JSON do người dùng chỉ định")
    ap.add_argument("--out", required=True, help="File phiếu Markdown đầu ra")
    ap.add_argument("--today", help="Ngày lập phiếu YYYY-MM-DD (mặc định hôm nay)")
    ap.add_argument("--overwrite-output", action="store_true",
                    help="Cho phép ghi đè file phiếu đầu ra đã tồn tại")
    args = ap.parse_args(argv)
    today = date.today()
    if args.today:
        try:
            today = date.fromisoformat(args.today)
        except ValueError:
            print("Lỗi: --today phải dạng YYYY-MM-DD", file=sys.stderr)
            return 2
    try:
        data = load_declaration(args.declaration)
        secret_hits = scan_secrets(data)
        decl = validate(data)
    except DeclarationError as exc:
        print(f"Lỗi khai báo: {exc}", file=sys.stderr)
        return 2
    out_path = Path(args.out)
    if out_path.resolve() == Path(args.declaration).resolve():
        print("Lỗi: file đầu ra trùng file khai báo, không ghi đè bản gốc", file=sys.stderr)
        return 2
    if out_path.is_symlink():
        print("Lỗi: file đầu ra là symlink, không ghi theo liên kết", file=sys.stderr)
        return 2
    if out_path.exists() and not args.overwrite_output:
        print("Lỗi: file đầu ra đã tồn tại, thêm --overwrite-output nếu muốn ghi đè phiếu cũ", file=sys.stderr)
        return 2
    report = assess(decl, today)
    text = render(decl, report, today, secret_hits)
    tmp = out_path.with_suffix(out_path.suffix + ".tmp")
    tmp.write_text(text, encoding="utf-8")
    tmp.replace(out_path)
    print(f"{report['verdict']} ({report['overall']}/100) -> {args.out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
