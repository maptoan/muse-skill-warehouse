#!/usr/bin/env python3
"""Mutation test: pha logic tren ban sao tam, probe phai phat hien (mutant bi giet)."""
import importlib.util, pathlib, sys, tempfile

ROOT = pathlib.Path(__file__).resolve().parents[1]
SRC = ROOT / 'prompt_registry.py'
MUTATIONS = [('if kind: raise ValueError', 'if False: raise ValueError', 'secret_gate'), ('if v["sha256"] == h:', 'if False:', 'dedup'), ('^[a-z0-9][a-z0-9-_]{0,63}$', '^.*$', 'name_regex')]

def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec); spec.loader.exec_module(mod)
    return mod

def probe(mod, kind):
    if kind == "name_regex":
        try:
            mod.check_name("../evil"); return False
        except ValueError:
            return True
    with tempfile.TemporaryDirectory() as td:
        reg = mod.Registry(td)
        if kind == "secret_gate":
            try:
                reg.add("a-prompt", "sk-" + "A" * 24); return False
            except ValueError:
                return True
        reg.add("a-prompt", "giong nhau")
        return reg.add("a-prompt", "giong nhau")["duplicate"] is True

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
