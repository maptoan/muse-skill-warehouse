#!/usr/bin/env python3
"""Quét tĩnh test frontend tìm mầm flaky + phân tích lịch sử chạy JSON. Chỉ đọc text, không thực thi JS."""
import json, re, sys
from pathlib import Path
def issue(c,m,s="warning",line=None): return {"code":c,"severity":s,"message":m,"line":line}
RULES=[
 ("FIXED_SLEEP",r"\b(sleep|waitForTimeout|setTimeout)\s*\(\s*\d{3,}","Chờ cố định dài: chờ điều kiện (expect.poll/waitFor) thay sleep"),
 ("ONLY",r"\b(test|it|describe)\.only\s*\(",".only lọt vào CI làm mất phủ test","error"),
 ("SKIP",r"\b(test|it|describe)\.skip\s*\(",".skip: ghi lý do + hạn gỡ, đừng để quên"),
 ("RETRY_MASK",r"retries\s*[:=]\s*[2-9]","Retry >=2 che flaky: retry chỉ để chẩn đoán, flaky phải sửa gốc"),
 ("REAL_NETWORK",r"https?://(?!localhost|127\.0\.0\.1)[a-z0-9.-]+\.[a-z]{2,}","Test gọi mạng thật: mock/stub hoặc fixture local"),
 ("UNSEEDED_RANDOM",r"Math\.random\s*\(","Math.random không seed: dữ liệu test không tái lập được"),
 ("WALL_CLOCK",r"(Date\.now\s*\(\)|new Date\s*\(\s*\))","Đồng hồ thật: đóng băng thời gian (fake timers/clock)"),
 ("BRITTLE_SELECTOR",r"(nth-child|nth-of-type|:nth-match|xpath=|//[a-z]+\[)","Selector giòn theo cấu trúc: ưu tiên role/label/test-id"),
 ("SHARED_STATE",r"\b(localStorage|sessionStorage)\.setItem","Ghi storage dùng chung: dọn trước/sau mỗi test (isolation)"),
 ("ORDER_DEP",r"(dependsOn|test\.describe\.serial|serial\s*:\s*true)","Phụ thuộc thứ tự/serial: test phải chạy độc lập, xáo thứ tự được"),
 ("NO_ASSERT",None,"Test không có assertion"),
 ("GLOBAL_MUTATION",r"\b(window|globalThis)\.[A-Za-z_$][\w$]*\s*=","Sửa global: rò trạng thái sang test khác"),
 ("HARD_WAIT_NETWORK",r"waitForLoadState\s*\(\s*['\"]networkidle","networkidle hay treo/flaky với polling/analytics"),
 ("FORCE_CLICK",r"click\s*\(\s*\{[^}]*force\s*:\s*true","force click che lỗi che phủ/disabled thật"),
]
def scan_text(text):
    out=[]; lines=text.splitlines()
    for rule in RULES:
        code,pat,msg=rule[0],rule[1],rule[2]; sev=rule[3] if len(rule)>3 else "warning"
        if pat is None: continue
        for i,l in enumerate(lines,1):
            if re.search(pat,l): out.append(issue(code,msg,sev,i))
    # test block không assertion (thô: đoạn giữa hai khai báo test/it)
    starts=[m.start() for m in re.finditer(r"\b(test|it)\s*\(",text)]
    for idx,s in enumerate(starts):
        seg=text[s:starts[idx+1] if idx+1<len(starts) else len(text)]
        if not re.search(r"\b(expect|assert|should)\b",seg):
            out.append(issue("NO_ASSERT","Test không có assertion (expect/assert)","error",text[:s].count("\n")+1))
    if starts and not re.search(r"\b(beforeEach|afterEach|beforeAll|afterAll|test\.beforeEach|test\.afterEach)\b",text):
        out.append(issue("NO_ISOLATION_HOOK","Không thấy hook dọn trạng thái (beforeEach/afterEach): kiểm isolation thủ công"))
    return out
def analyze_runs(runs):
    """runs: [{test, results:['pass'|'fail',...]}] qua nhiều lượt chạy cùng code."""
    out=[]; stats=[]
    for r in runs:
        res=r.get("results") or []; n=len(res); fails=sum(1 for x in res if x=="fail"); passes=n-fails
        flaky=0<fails<n
        stats.append({"test":r.get("test"),"runs":n,"fails":fails,"flake_rate":round(fails/n,3) if n else 0,"flaky":flaky})
        if flaky: out.append(issue("FLAKY",f"{r.get('test')}: flaky {fails}/{n} lượt fail cùng code — cách ly (quarantine) + sửa gốc, không tăng retry","error"))
        elif n and fails==n: out.append(issue("ALWAYS_FAIL",f"{r.get('test')}: fail {n}/{n} — lỗi thật, không phải flaky","error"))
        if r.get("passed_on_retry"): out.append(issue("RETRY_PASSED",f"{r.get('test')}: chỉ pass nhờ retry — tính là flaky, ghi sổ"))
    return stats,out
def main(argv):
    if len(argv)<2: print("Dùng: flaky_scan.py <file-test...> | --runs runs.json"); return 2
    if argv[1]=="--runs":
        data=json.loads(Path(argv[2]).read_text(encoding="utf-8"))
        stats,iss=analyze_runs(data.get("runs",data) if isinstance(data,dict) else data)
        print(json.dumps({"ok":not any(x["severity"]=="error" for x in iss),"stats":stats,"issues":iss},ensure_ascii=False,indent=2))
        return 0 if not any(x["severity"]=="error" for x in iss) else 1
    all_iss=[]
    for f in argv[1:]:
        for x in scan_text(Path(f).read_text(encoding="utf-8",errors="replace")):
            x=dict(x); x["file"]=f; all_iss.append(x)
    print(json.dumps({"ok":not any(x["severity"]=="error" for x in all_iss),"issues":all_iss},ensure_ascii=False,indent=2))
    return 0 if not any(x["severity"]=="error" for x in all_iss) else 1
if __name__=="__main__": raise SystemExit(main(sys.argv))
