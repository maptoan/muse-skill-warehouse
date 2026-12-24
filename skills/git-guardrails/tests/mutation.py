#!/usr/bin/env python3
"""Mutation test: pha logic tren ban sao tam, probe phai phat hien (mutant bi giet)."""
import importlib.util, pathlib, sys, tempfile

ROOT = pathlib.Path(__file__).resolve().parents[1]
SRC = ROOT / 'git_guardrails.py'
MUTATIONS = [('"--hard" in longs', 'False and "--hard" in longs', 'reset_hard'), ('if "f" in flags or "--force" in longs: return verdict(BLOCK, "clean', 'if False: return verdict(BLOCK, "clean', 'clean_f'), ('if "--force" in longs or "f" in flags: return verdict(BLOCK, "push', 'if False: return verdict(BLOCK, "push', 'push_force'), ('if "D" in flags: return verdict(BLOCK', 'if False: return verdict(BLOCK', 'branch_D')]

def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec); spec.loader.exec_module(mod)
    return mod

def probe(mod, kind):
    cmds = {"reset_hard": "git reset --hard", "clean_f": "git clean -fd", "push_force": "git push --force", "branch_D": "git branch -D x"}
    return mod.analyze(cmds[kind])["level"] == "BLOCK"

def main():
    orig = load(SRC, "orig_mod")
    src_text = SRC.read_text(encoding="utf-8")
    killed = 0
    for i, (old, new, kind) in enumerate(MUTATIONS, 1):
        assert old in src_text, f"mutation {i}: khong tim thay mau goc"
        assert probe(orig, kind) is True, f"probe {kind} sai tren ban goc"
        with tempfile.TemporaryDirectory() as td:
            p = pathlib.Path(td) / "mutant.py"
            p.write_text(src_text.replace(old, new, 1), encoding="utf-8")
            mut = load(p, f"mutant_{i}")
            alive = probe(mut, kind)
        status = "KILLED" if not alive else "SURVIVED"
        killed += (not alive)
        print(f"mutation {i} ({kind}): {status}")
    print(f"mutation: {killed}/{len(MUTATIONS)} killed")
    return 0 if killed == len(MUTATIONS) else 1

if __name__ == "__main__":
    sys.exit(main())
