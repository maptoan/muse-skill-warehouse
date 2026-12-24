#!/usr/bin/env python3
"""Tài liệu -> bài học trích nguồn theo đoạn (P1, P2...) + câu hỏi ôn.
Mọi ý/câu hỏi đều trỏ về đoạn gốc; không thêm kiến thức ngoài tài liệu."""
import argparse, json, re, sys

SECRET_RE = re.compile(r"(AIza[0-9A-Za-z_\-]{10,}|sk-[A-Za-z0-9]{16,}|ghp_[A-Za-z0-9]{16,})")
BOLD_RE = re.compile(r"\*\*([^*]{2,60})\*\*")
SENT_RE = re.compile(r"[^.!?…]+[.!?…]")

def split_paragraphs(text):
    paras = []
    for block in re.split(r"\n\s*\n", text.strip()):
        b = " ".join(block.split())
        if b:
            paras.append(b)
    return paras

def key_sentences(para):
    sents = [s.strip() for s in SENT_RE.findall(para) if len(s.strip()) >= 20]
    scored = []
    for idx, s in enumerate(sents):
        score = 0
        if BOLD_RE.search(s):
            score += 3
        if re.search(r"\blà\b|\bgọi là\b|\bđịnh nghĩa\b", s, re.I):
            score += 2
        if idx == 0:
            score += 1
        scored.append((score, idx, s))
    scored.sort(key=lambda x: (-x[0], x[1]))
    return [s for _, _, s in scored[:2]]

def cloze(sentence):
    m = BOLD_RE.search(sentence)
    if m:
        term = m.group(1)
        return sentence.replace(m.group(0), "_____", 1), term
    m = re.search(r"^(.{2,60}?)\s+là\s+", sentence)
    if m:
        term = m.group(1).strip("#-* ")
        return sentence.replace(term, "_____", 1), term
    return None, None

def build(text):
    if SECRET_RE.search(text):
        return {"error": "Tài liệu chứa chuỗi giống secret — dừng, khử nhạy cảm trước."}
    paras = split_paragraphs(text)
    if not paras:
        return {"error": "Tài liệu trống."}
    lessons, questions = [], []
    for n, para in enumerate(paras, 1):
        pid = f"P{n}"
        heading = para.lstrip("# ").split(".")[0][:80] if para.startswith("#") else None
        points = key_sentences(para)
        if heading and not points:
            points = [heading]
        for s in points:
            lessons.append({"point": s.replace("**", ""), "source": pid})
            q, answer = cloze(s)
            if q:
                questions.append({"question": q.replace("**", ""), "answer": answer, "source": pid})
    return {"paragraphs": len(paras), "lessons": lessons, "review_questions": questions,
            "note": "Chỉ dùng nội dung trong tài liệu; mỗi ý/câu hỏi kèm mã đoạn nguồn."}

def main(argv=None):
    p = argparse.ArgumentParser(description="Bài học + câu hỏi ôn từ tài liệu, có trích nguồn đoạn.")
    p.add_argument("file")
    a = p.parse_args(argv)
    with open(a.file, encoding="utf-8") as f:
        result = build(f.read())
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 2 if "error" in result else 0

if __name__ == "__main__":
    sys.exit(main())
