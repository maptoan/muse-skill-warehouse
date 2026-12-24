#!/usr/bin/env python3
"""Sinh ca test pairwise (covering array 2-way) greedy xác định, tôn trọng ràng buộc cấm tổ hợp."""
import itertools, json, sys
from pathlib import Path
def validate(params,constraints):
    if not isinstance(params,dict) or len(params)<2: raise ValueError("params cần >=2 tham số")
    for k,v in params.items():
        if not isinstance(v,list) or not v: raise ValueError(f"{k}: values phải list không rỗng")
        if len(set(map(str,v)))!=len(v): raise ValueError(f"{k}: giá trị trùng")
    for c in constraints or []:
        if not isinstance(c,dict) or len(c)<2: raise ValueError("mỗi constraint cấm tổ hợp >=2 tham số")
        for k,v in c.items():
            if k not in params: raise ValueError(f"constraint tham số lạ: {k}")
            if v not in params[k]: raise ValueError(f"constraint giá trị lạ: {k}={v!r}")
def forbidden(case,constraints):
    return any(all(case.get(k)==v for k,v in c.items()) for c in constraints or [])
def all_pairs(params):
    keys=list(params); pairs=set()
    for a,b in itertools.combinations(keys,2):
        for va in params[a]:
            for vb in params[b]: pairs.add((a,va,b,vb))
    return pairs
def feasible_pairs(params,constraints):
    """Cặp khả thi = tồn tại ít nhất một ca đầy đủ chứa cặp mà không vi phạm cấm (brute-force khi nhỏ, else kiểm cặp trực tiếp)."""
    keys=list(params); total=1
    for k in keys: total*=len(params[k])
    pairs=all_pairs(params)
    if total>200000:
        return {p for p in pairs if not forbidden({p[0]:p[1],p[2]:p[3]},constraints)}
    ok=set()
    for combo in itertools.product(*[params[k] for k in keys]):
        case=dict(zip(keys,combo))
        if forbidden(case,constraints): continue
        for a,b in itertools.combinations(keys,2): ok.add((a,case[a],b,case[b]))
    return ok
def covered_by(case):
    return {(a,case[a],b,case[b]) for a,b in itertools.combinations(case,2)}
def generate(params,constraints=None,seed_cases=None):
    constraints=constraints or []; validate(params,constraints)
    keys=list(params); need=feasible_pairs(params,constraints); cases=[]
    for sc in seed_cases or []:
        if set(sc)!=set(keys): raise ValueError("seed case phải đủ mọi tham số")
        if forbidden(sc,constraints): raise ValueError(f"seed case vi phạm constraint: {sc}")
        cases.append(dict(sc)); need-=covered_by(sc)
    # greedy: mỗi vòng thử mọi ứng viên nếu không gian vừa; lớn thì dựng từng tham số chọn giá trị phủ nhiều nhất
    total=1
    for k in keys: total*=len(params[k])
    guard=0
    while need:
        guard+=1
        if guard>10000: raise RuntimeError("không hội tụ")
        best=None; best_gain=-1
        if total<=60000:
            for combo in itertools.product(*[params[k] for k in keys]):
                case=dict(zip(keys,combo))
                if forbidden(case,constraints): continue
                gain=len(covered_by(case)&need)
                if gain>best_gain: best,best_gain=case,gain
        else:
            # heuristic xác định: bắt đầu từ cặp chưa phủ đầu tiên, điền dần
            a,va,b,vb=sorted(need,key=str)[0]; case={a:va,b:vb}
            for k in keys:
                if k in case: continue
                cand_best=None; cand_gain=-1
                for v in params[k]:
                    trial=dict(case); trial[k]=v
                    gain=sum(1 for p in need if p[0] in trial and p[2] in trial and trial[p[0]]==p[1] and trial[p[2]]==p[3])
                    if gain>cand_gain: cand_best,cand_gain=v,gain
                case[k]=cand_best
            if forbidden(case,constraints):
                # thử hoán đổi một giá trị để thoát cấm, giữ cặp đích nếu được
                fixed=None
                for k in keys:
                    for v in params[k]:
                        t=dict(case); t[k]=v
                        if not forbidden(t,constraints): fixed=t; break
                    if fixed: break
                if fixed is None: raise RuntimeError("không dựng được ca khả thi cho cặp còn lại")
                case=fixed
            best=case; best_gain=len(covered_by(case)&need)
        if best is None or best_gain<=0: raise RuntimeError("còn cặp khả thi nhưng không ca nào phủ được")
        cases.append(best); need-=covered_by(best)
    return cases
def coverage(params,cases,constraints=None):
    need=feasible_pairs(params,constraints or [])
    got=set()
    for c in cases: got|=covered_by(c)
    return {"feasible_pairs":len(need),"covered":len(need&got),"missing":sorted(map(str,need-got)),
            "coverage_pct":round(100*len(need&got)/len(need),2) if need else 100.0}
def main(argv):
    if len(argv)!=2: print("Dùng: pairwise.py <model.json>  # {params:{...},constraints:[{...}],seed_cases:[...]}"); return 2
    d=json.loads(Path(argv[1]).read_text(encoding="utf-8"))
    cases=generate(d["params"],d.get("constraints"),d.get("seed_cases"))
    print(json.dumps({"cases":cases,"count":len(cases),"coverage":coverage(d["params"],cases,d.get("constraints"))},ensure_ascii=False,indent=2))
    return 0
if __name__=="__main__":
    try: raise SystemExit(main(sys.argv))
    except Exception as ex: print(json.dumps({"ok":False,"error":str(ex)},ensure_ascii=False)); raise SystemExit(1)
