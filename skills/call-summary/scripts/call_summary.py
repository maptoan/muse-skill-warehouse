#!/usr/bin/env python3
"""Transcript -> tóm tắt/việc/nháp email. Chỉ trích từ dòng có thật, kèm số dòng.
Không gửi gì, không network. Nháp luôn gắn nhãn CHƯA GỬI."""
import argparse, json, re, sys

SECRET_RE = re.compile(r"(AIza[0-9A-Za-z_\-]{10,}|sk-[A-Za-z0-9]{16,}|ghp_[A-Za-z0-9]{16,})")
LINE_RE = re.compile(r"^(?:\[[^\]]*\]\s*)?([^:\n]{1,40}):\s*(.+)$")
DECISION = ("quyết định", "chốt", "đồng ý", "thống nhất", "kết luận")
ACTION = ("sẽ ", "cần ", "phụ trách", "làm giúp", "gửi giúp", "chuẩn bị", "hoàn thành")
DUE_RE = re.compile(r"(?:trước|hạn|vào|ngày)\s+(\d{1,2}/\d{1,2}/\d{4}|\d{4}-\d{2}-\d{2})", re.I)

def parse(text):
    turns, warnings = [], []
    for i, raw in enumerate(text.splitlines(), 1):
        line = raw.strip()
        if not line:
            continue
        if SECRET_RE.search(line):
            warnings.append({"line": i, "code": "SECRET_LIKE",
                             "message": "Dòng giống secret — đã loại khỏi đầu ra, kiểm tra lại transcript."})
            continue
        m = LINE_RE.match(line)
        if m:
            turns.append({"line": i, "speaker": m.group(1).strip(), "text": m.group(2).strip()})
        else:
            turns.append({"line": i, "speaker": None, "text": line})
    return turns, warnings

def summarize(text):
    turns, warnings = parse(text)
    speakers = sorted({t["speaker"] for t in turns if t["speaker"]})
    decisions, actions, questions = [], [], []
    for t in turns:
        low = t["text"].lower()
        if any(k in low for k in DECISION):
            decisions.append({"text": t["text"], "speaker": t["speaker"], "line": t["line"]})
        if any(k in low for k in ACTION):
            due = DUE_RE.search(t["text"])
            actions.append({"text": t["text"], "owner": t["speaker"] or "chưa rõ",
                            "due": due.group(1) if due else None, "line": t["line"]})
        if t["text"].rstrip().endswith("?"):
            questions.append({"text": t["text"], "speaker": t["speaker"], "line": t["line"]})
    draft_lines = ["[NHÁP — CHƯA GỬI, cần người duyệt nguyên văn trước khi gửi]",
                   "Chủ đề: Tóm tắt cuộc gọi", "", "Quyết định:"]
    draft_lines += [f"- {d['text']} (dòng {d['line']})" for d in decisions] or ["- (không ghi nhận quyết định trong transcript)"]
    draft_lines += ["", "Việc tiếp theo:"]
    draft_lines += [f"- {a['text']} — chủ: {a['owner']}, hạn: {a['due'] or 'chưa nêu'} (dòng {a['line']})"
                    for a in actions] or ["- (không ghi nhận việc tiếp theo trong transcript)"]
    return {"speakers": speakers, "turns": len(turns), "decisions": decisions,
            "actions": actions, "open_questions": questions, "warnings": warnings,
            "email_draft": "\n".join(draft_lines), "sent": False}

def main(argv=None):
    p = argparse.ArgumentParser(description="Tóm tắt transcript cuộc gọi (không gửi email).")
    p.add_argument("file")
    a = p.parse_args(argv)
    with open(a.file, encoding="utf-8") as f:
        result = summarize(f.read())
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0

if __name__ == "__main__":
    sys.exit(main())
