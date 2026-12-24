#!/usr/bin/env python3
"""Ra text lenh Git: ALLOW/WARN/BLOCK. Chi phan tich text, khong chay git, khong cai hook."""
import argparse, json, re, shlex, sys

BLOCK, WARN, ALLOW = "BLOCK", "WARN", "ALLOW"
RANK = {ALLOW: 0, WARN: 1, BLOCK: 2}
SAFE = {"status","log","diff","show","add","commit","fetch","pull","merge","mv","blame",
        "describe","rev-parse","ls-files","grep","shortlog","help","version","config"}
GLOBAL_WITH_VAL = {"-C","-c","--git-dir","--work-tree","--namespace","--exec-path","--super-prefix"}
GLOBAL_FLAG = {"-p","--paginate","--no-pager","--bare","--literal-pathspecs","--no-optional-locks",
               "--icase-pathspecs","--glob-pathspecs","--noglob-pathspecs","--attr-source"}

def split_commands(text):
    parts, buf, quote = [], [], None
    i = 0
    while i < len(text):
        ch = text[i]
        if quote:
            buf.append(ch)
            if ch == quote: quote = None
            i += 1; continue
        if ch in "'\"": quote = ch; buf.append(ch); i += 1; continue
        if text.startswith("&&", i) or text.startswith("||", i):
            parts.append("".join(buf)); buf = []; i += 2; continue
        if ch in ";|\n":
            parts.append("".join(buf)); buf = []; i += 1; continue
        buf.append(ch); i += 1
    if "".join(buf).strip(): parts.append("".join(buf))
    return [p.strip() for p in parts if p.strip()]

def tokens(cmd):
    try: return shlex.split(cmd)
    except ValueError: return cmd.split()

def short_flags(args):
    out = set()
    for a in args:
        if re.fullmatch(r"-[A-Za-z]+", a): out.update(a[1:])
    return out

def verdict(level, reason, alt=""):
    return {"level": level, "reason": reason, "safer_alternative": alt}

def analyze_one(cmd):
    low = cmd.lower()
    if re.search(r"\brm\s+(-[a-z]*[rf][a-z]*\s+)+(\./)?\.git\b", low) or ".git" in low and re.search(r"\brm\s+-[a-z]*r", low):
        return verdict(BLOCK, "xoa thu muc .git = mat toan bo lich su repo", "sao luu repo truoc; dung git worktree/clone rieng")
    if re.search(r"\|\s*(sh|bash|zsh)\b", low) or re.search(r"\beval\b", low):
        return verdict(BLOCK, "ong lenh vao shell/eval khong ra duoc noi dung that", "in noi dung ra doc truoc, chay tung lenh da ra")
    toks = tokens(cmd)
    # sh -c "...git ..." : de quy chuoi trong
    for t in toks:
        if "git " in t and t.strip() != cmd.strip():
            inner = analyze(t)
            if RANK[inner["level"]] > 0:
                return verdict(inner["level"], "lenh boc trong chuoi: " + "; ".join(inner["reasons"]),
                               "; ".join(x for x in inner["safer_alternatives"] if x))
    # tim git, bo qua env assignment / sudo / command / env
    idx = None
    for i, t in enumerate(toks):
        base = t.rsplit("/", 1)[-1]
        if base == "git": idx = i; break
        if re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*=.*", t) or base in ("sudo","command","env","nice","time"):
            continue
        return verdict(ALLOW, "khong phai lenh git")
    if idx is None:
        return verdict(ALLOW, "khong phai lenh git")
    args = toks[idx+1:]
    while args:
        a = args[0]
        if a in GLOBAL_WITH_VAL: args = args[2:]
        elif any(a.startswith(g + "=") for g in GLOBAL_WITH_VAL): args = args[1:]
        elif a in GLOBAL_FLAG: args = args[1:]
        else: break
    if not args:
        return verdict(ALLOW, "git khong lenh con")
    sub, rest = args[0], args[1:]
    flags = short_flags(rest)
    longs = {a.split("=")[0] for a in rest if a.startswith("--")}
    plain = [a for a in rest if not a.startswith("-")]

    if sub == "reset":
        if "--hard" in longs: return verdict(BLOCK, "reset --hard xoa thay doi chua commit va lui lich su", "git stash push -u (giu lai duoc) hoac git reset --soft")
        if longs & {"--merge","--keep"}: return verdict(WARN, "reset --merge/--keep co the mat thay doi", "git stash push truoc")
        return verdict(WARN, "reset thay doi index/lich su cuc bo", "kiem tra git status/diff truoc")
    if sub == "clean":
        if "n" in flags or "--dry-run" in longs: return verdict(ALLOW, "clean dry-run chi liet ke")
        if "f" in flags or "--force" in longs: return verdict(BLOCK, "clean -f xoa file chua theo doi khong khoi phuc duoc", "git clean -nd xem truoc; chuyen file can giu ra ngoai")
        return verdict(WARN, "clean can -n de xem truoc", "git clean -nd")
    if sub == "push":
        if "--force" in longs or "f" in flags: return verdict(BLOCK, "push --force ghi de lich su remote", "push thuong; neu bat buoc dung --force-with-lease sau khi chu repo duyet")
        if "--mirror" in longs or "--delete" in longs or "d" in flags: return verdict(BLOCK, "push --mirror/--delete xoa/ghi de ref remote", "xoa branch remote rieng le sau khi xac nhan ten")
        if any(p.startswith("+") for p in plain): return verdict(BLOCK, "refspec +... la force push an", "bo dau + o refspec")
        if any(a.startswith("--force-with-lease") for a in rest): return verdict(WARN, "force-with-lease van ghi de lich su remote", "fetch truoc, xac nhan khong ai day len branch nay")
        return verdict(ALLOW, "push thuong")
    if sub == "branch":
        if "D" in flags: return verdict(BLOCK, "branch -D xoa branch chua merge, mat commit", "git branch -d (chi xoa khi da merge); ghi lai hash truoc")
        if "--delete" in longs and ("--force" in longs or "f" in flags): return verdict(BLOCK, "branch --delete --force tuong duong -D", "git branch -d")
        if "d" in flags or "--delete" in longs: return verdict(WARN, "xoa branch", "xac nhan branch da merge: git branch --merged")
        if "f" in flags or "--force" in longs: return verdict(WARN, "branch -f di chuyen con tro branch", "ghi lai hash cu truoc")
        return verdict(ALLOW, "branch liet ke/tao")
    if sub == "checkout":
        if "--" in rest or any(p in (".","./","*") for p in plain): return verdict(BLOCK, "checkout --/. huy thay doi chua commit", "git stash push -- <file> hoac git diff > patch truoc")
        if "f" in flags or "--force" in longs: return verdict(BLOCK, "checkout -f huy thay doi chua commit", "git stash push -u truoc")
        return verdict(ALLOW, "checkout branch/file da chi dinh")
    if sub == "switch":
        if "--discard-changes" in longs or "f" in flags or "--force" in longs: return verdict(BLOCK, "switch --discard-changes huy thay doi chua commit", "git stash push truoc roi switch")
        return verdict(ALLOW, "switch branch")
    if sub == "restore":
        if "--staged" in longs and "--worktree" not in longs and "W" not in flags:
            return verdict(WARN, "restore --staged chi bo khoi index", "kiem tra git status sau khi chay")
        return verdict(BLOCK, "restore pathspec huy thay doi chua commit", "git stash push -- <file> hoac luu patch truoc")
    if sub == "stash":
        action = plain[0] if plain else "push"
        if action in ("drop","clear"): return verdict(BLOCK, "stash drop/clear xoa stash khong khoi phuc de", "git stash list; git stash show -p truoc khi bo")
        if action == "pop": return verdict(WARN, "stash pop ap va xoa stash, xung dot kho lui", "git stash apply truoc, on roi moi drop")
        return verdict(ALLOW, "stash " + action)
    if sub in ("filter-branch","filter-repo"):
        return verdict(BLOCK, sub + " viet lai toan bo lich su", "clone rieng de thu, khong chay tren repo chinh")
    if sub == "reflog" and plain and plain[0] == "expire":
        return verdict(BLOCK, "reflog expire xoa duong khoi phuc commit", "de reflog het han tu nhien")
    if sub == "gc" and any(a.startswith("--prune") for a in rest):
        return verdict(BLOCK, "gc --prune xoa object khong con ref som", "git gc thuong")
    if sub == "update-ref" and "d" in flags:
        return verdict(BLOCK, "update-ref -d xoa ref truc tiep", "dung lenh branch/tag cap cao")
    if sub == "worktree" and plain and plain[0] == "remove":
        if "--force" in longs or "f" in flags: return verdict(BLOCK, "worktree remove --force xoa ca thay doi chua commit", "commit/stash trong worktree truoc")
        return verdict(WARN, "xoa worktree", "kiem tra worktree sach truoc")
    if sub == "submodule" and plain and plain[0] == "deinit":
        return verdict(BLOCK, "submodule deinit xoa noi dung submodule", "sao luu thay doi trong submodule truoc")
    if sub == "rm":
        if "--cached" in longs: return verdict(WARN, "rm --cached bo file khoi index", "xac nhan chi bo theo doi, khong xoa file")
        return verdict(BLOCK, "git rm xoa file khoi cay lam viec", "git rm --cached neu chi muon bo theo doi")
    if sub == "rebase":
        return verdict(WARN, "rebase viet lai lich su cuc bo", "lam tren branch rieng, ghi hash truoc")
    if sub == "commit" and "--amend" in longs:
        return verdict(WARN, "commit --amend viet lai commit cuoi", "chi amend commit chua push")
    if sub == "tag" and ("d" in flags or "f" in flags or "--delete" in longs or "--force" in longs):
        return verdict(WARN, "xoa/di chuyen tag", "ghi lai hash tag cu")
    if sub == "remote" and plain and plain[0] in ("remove","rm","set-url"):
        return verdict(WARN, "thay doi remote", "git remote -v kiem tra truoc/sau")
    if sub in SAFE:
        if sub == "commit" and "--no-verify" in longs: return verdict(WARN, "commit --no-verify bo qua hook kiem tra", "chay hook, sua loi thay vi bo qua")
        if sub == "config" and any(p in plain for p in ("--unset","--remove-section")): return verdict(WARN, "xoa cau hinh git", "ghi lai gia tri cu")
        return verdict(ALLOW, sub + " thuong")
    if sub in ("cherry-pick","revert","bisect","notes","sparse-checkout","lfs"):
        return verdict(WARN, sub + " thay doi trang thai repo", "kiem tra git status truoc/sau")
    return verdict(WARN, "lenh con/alias khong ro: " + sub, "kiem tra alias: git config --get alias." + sub)

def analyze(text):
    if re.search(r"\|\s*(sh|bash|zsh)\b", text.lower()):
        v = verdict(BLOCK, "ong lenh vao shell khong ra duoc noi dung that",
                    "in noi dung ra doc truoc, chay tung lenh da ra")
        return {"level": BLOCK, "results": [{"command": text, **v}],
                "reasons": [v["reason"]], "safer_alternatives": [v["safer_alternative"]]}
    results = []
    for cmd in split_commands(text):
        v = analyze_one(cmd)
        results.append({"command": cmd, **v})
    level = max((r["level"] for r in results), key=lambda x: RANK[x], default=ALLOW)
    return {"level": level, "results": results,
            "reasons": [r["reason"] for r in results],
            "safer_alternatives": [r["safer_alternative"] for r in results]}

def main(argv=None):
    p = argparse.ArgumentParser(description="Ra text lenh Git (khong chay git).")
    p.add_argument("command", nargs="*", help="lenh can ra")
    p.add_argument("--file", help="file moi dong 1 lenh")
    p.add_argument("--json", action="store_true")
    # Tach tay: lenh git chua co --hard/--force... khong duoc de argparse nuot lam option cua minh.
    argv = list(argv) if argv is not None else sys.argv[1:]
    json_out, file_in, cmd_parts = False, None, []
    i = 0
    while i < len(argv):
        if argv[i] == "--json": json_out = True; i += 1
        elif argv[i] == "--file" and not cmd_parts and i + 1 < len(argv):
            file_in = argv[i + 1]; i += 2
        elif argv[i] == "--" and not cmd_parts: i += 1
        else: cmd_parts.append(argv[i]); i += 1
    class A: pass
    a = A(); a.json = json_out; a.file = file_in; a.command = cmd_parts
    lines = []
    if a.file:
        with open(a.file, encoding="utf-8") as f:
            lines = [ln.strip() for ln in f if ln.strip() and not ln.strip().startswith("#")]
    elif a.command:
        lines = [" ".join(a.command)]
    else:
        p.error("can lenh hoac --file")
    outs = [analyze(ln) for ln in lines]
    level = max((o["level"] for o in outs), key=lambda x: RANK[x], default=ALLOW)
    if a.json:
        print(json.dumps({"level": level, "lines": outs}, ensure_ascii=False, indent=2))
    else:
        for ln, o in zip(lines, outs):
            print(f"[{o['level']}] {ln}")
            for r in o["results"]:
                if r["level"] != ALLOW:
                    print(f"  - {r['reason']}")
                    if r["safer_alternative"]: print(f"    an toan hon: {r['safer_alternative']}")
    return {ALLOW: 0, WARN: 1, BLOCK: 2}[level]

if __name__ == "__main__":
    sys.exit(main())
