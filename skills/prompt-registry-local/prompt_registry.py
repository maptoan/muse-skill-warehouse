#!/usr/bin/env python3
"""Dang ky prompt local version/hash/diff, append-only. Khong mang, khong luu secret."""
import argparse, difflib, hashlib, json, os, re, sys
from datetime import datetime, timezone

NAME_RE = re.compile(r"^[a-z0-9][a-z0-9-_]{0,63}$")
SECRET_PATTERNS = [
    ("api_key", re.compile(r"(sk-[A-Za-z0-9]{20,}|AIza[A-Za-z0-9_-]{30,}|ghp_[A-Za-z0-9]{30,}|AKIA[A-Z0-9]{16})")),
    ("private_key", re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----")),
    ("bearer", re.compile(r"(?i)bearer\s+[A-Za-z0-9._-]{20,}")),
    ("password_field", re.compile(r"(?i)(password|mat_khau)\s*[:=]\s*\S{6,}")),
]

def sha(text): return hashlib.sha256(text.encode("utf-8")).hexdigest()

def check_name(name):
    if not NAME_RE.match(name or ""):
        raise ValueError("ten prompt phai khop [a-z0-9][a-z0-9-_]{0,63}")
    return name

def find_secret(text):
    for kind, rx in SECRET_PATTERNS:
        if rx.search(text): return kind
    return None

class Registry:
    def __init__(self, root):
        self.root = root
    def _dir(self, name): return os.path.join(self.root, check_name(name))
    def _meta_path(self, name): return os.path.join(self._dir(name), "meta.json")
    def load_meta(self, name):
        p = self._meta_path(name)
        if not os.path.exists(p): return {"name": name, "versions": []}
        with open(p, encoding="utf-8") as f: return json.load(f)
    def _save_meta(self, name, meta):
        d = self._dir(name); os.makedirs(d, exist_ok=True)
        tmp = self._meta_path(name) + ".tmp"
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump(meta, f, ensure_ascii=False, indent=2)
        os.replace(tmp, self._meta_path(name))
    def add(self, name, text, message=""):
        check_name(name)
        kind = find_secret(text)
        if kind: raise ValueError(f"noi dung chua mau giong secret ({kind}) - tu choi luu")
        if not text.strip(): raise ValueError("prompt rong")
        meta = self.load_meta(name)
        h = sha(text)
        for v in meta["versions"]:
            if v["sha256"] == h:
                return {"name": name, "version": v["version"], "sha256": h, "duplicate": True}
        version = len(meta["versions"]) + 1
        d = self._dir(name); os.makedirs(d, exist_ok=True)
        path = os.path.join(d, f"v{version:03d}.txt")
        if os.path.exists(path): raise ValueError("version da ton tai, khong ghi de")
        with open(path, "x", encoding="utf-8") as f: f.write(text)
        meta["versions"].append({"version": version, "sha256": h, "chars": len(text),
                                 "message": message,
                                 "created_at": datetime.now(timezone.utc).isoformat()})
        self._save_meta(name, meta)
        return {"name": name, "version": version, "sha256": h, "duplicate": False}
    def list(self):
        if not os.path.isdir(self.root): return []
        out = []
        for name in sorted(os.listdir(self.root)):
            if NAME_RE.match(name) and os.path.isdir(os.path.join(self.root, name)):
                meta = self.load_meta(name)
                if meta["versions"]:
                    last = meta["versions"][-1]
                    out.append({"name": name, "versions": len(meta["versions"]),
                                "latest": last["version"], "sha256": last["sha256"]})
        return out
    def show(self, name, version=None):
        meta = self.load_meta(name)
        if not meta["versions"]: raise ValueError("chua co prompt " + name)
        v = version or meta["versions"][-1]["version"]
        path = os.path.join(self._dir(name), f"v{v:03d}.txt")
        if not os.path.exists(path): raise ValueError(f"khong co version {v}")
        with open(path, encoding="utf-8") as f: return f.read()
    def diff(self, name, v1, v2):
        a, b = self.show(name, v1), self.show(name, v2)
        return "".join(difflib.unified_diff(
            a.splitlines(keepends=True), b.splitlines(keepends=True),
            fromfile=f"{name}@v{v1}", tofile=f"{name}@v{v2}"))
    def verify(self):
        problems = []
        for item in self.list():
            meta = self.load_meta(item["name"])
            for v in meta["versions"]:
                try: text = self.show(item["name"], v["version"])
                except (OSError, ValueError):
                    problems.append(f"{item['name']}@v{v['version']}: thieu file"); continue
                if sha(text) != v["sha256"]:
                    problems.append(f"{item['name']}@v{v['version']}: hash lech")
        return problems

def main(argv=None):
    p = argparse.ArgumentParser(description="Prompt registry local.")
    p.add_argument("--root", default="./prompt-registry-data")
    sub = p.add_subparsers(dest="cmd", required=True)
    pa = sub.add_parser("add"); pa.add_argument("name")
    pa.add_argument("--file"); pa.add_argument("--text"); pa.add_argument("--message", default="")
    sub.add_parser("list")
    ps = sub.add_parser("show"); ps.add_argument("name"); ps.add_argument("--version", type=int)
    pd = sub.add_parser("diff"); pd.add_argument("name"); pd.add_argument("v1", type=int); pd.add_argument("v2", type=int)
    sub.add_parser("verify")
    a = p.parse_args(argv)
    reg = Registry(a.root)
    try:
        if a.cmd == "add":
            if a.file:
                with open(a.file, encoding="utf-8") as f: text = f.read()
            elif a.text is not None: text = a.text
            else: p.error("add can --file hoac --text")
            r = reg.add(a.name, text, a.message)
            print(f"{r['name']}@v{r['version']} sha256:{r['sha256'][:12]}"
                  + (" (trung noi dung, khong tao version moi)" if r["duplicate"] else ""))
        elif a.cmd == "list":
            for it in reg.list():
                print(f"{it['name']}: {it['versions']} version, moi nhat v{it['latest']} sha256:{it['sha256'][:12]}")
        elif a.cmd == "show":
            sys.stdout.write(reg.show(a.name, a.version))
        elif a.cmd == "diff":
            sys.stdout.write(reg.diff(a.name, a.v1, a.v2) or "(khong khac nhau)\n")
        elif a.cmd == "verify":
            problems = reg.verify()
            if problems:
                print("LECH:"); [print("-", x) for x in problems]; return 1
            print("OK: moi version khop hash")
    except (OSError, ValueError) as e:
        print(f"LOI: {e}", file=sys.stderr); return 2
    return 0

if __name__ == "__main__":
    sys.exit(main())
