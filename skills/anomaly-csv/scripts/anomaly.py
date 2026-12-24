#!/usr/bin/env python3
"""Phát hiện bất thường robust (median/MAD) trên CSV local. Stdlib, offline, chỉ-đọc."""
import csv, json, statistics, sys

def median(xs): return statistics.median(xs)
def mad(xs, med=None):
    med = median(xs) if med is None else med
    return median([abs(x-med) for x in xs])

def analyze(values, threshold=3.5, drift_threshold=2.0):
    """values: list float theo thứ tự thời gian. Trả dict spike/dip/drift."""
    n=len(values)
    if n<4: return {"n":n,"error":"cần >=4 điểm số","anomalies":[],"drift":None}
    med=median(values); m=mad(values,med)
    anomalies=[]
    for i,x in enumerate(values):
        if m==0:
            z=0.0 if x==med else float("inf")
        else:
            z=0.6745*(x-med)/m
        if abs(z)>=threshold:
            anomalies.append({"index":i,"value":x,"robust_z":round(z,3) if z!=float("inf") else "inf",
                              "kind":"spike" if x>med else "dip"})
    half=n//2
    med1,med2=median(values[:half]),median(values[half:])
    scale=m if m>0 else (abs(med)*0.01 or 1.0)
    drift_score=abs(med2-med1)/scale
    drift={"median_first_half":med1,"median_second_half":med2,
           "score":round(drift_score,3),"flagged":drift_score>=drift_threshold,
           "direction":"up" if med2>med1 else ("down" if med2<med1 else "flat")}
    return {"n":n,"median":med,"mad":m,"threshold":threshold,"anomalies":anomalies,"drift":drift}

def read_column(path,column):
    values=[]; skipped=0
    with open(path,newline="",encoding="utf-8-sig") as f:
        reader=csv.DictReader(f)
        if reader.fieldnames is None or column not in reader.fieldnames:
            raise ValueError(f"cột {column!r} không có; cột hiện có: {reader.fieldnames}")
        for row in reader:
            raw=(row.get(column) or "").strip().replace(",","")
            try: values.append(float(raw))
            except ValueError: skipped+=1
    return values,skipped

def main(argv):
    if len(argv)!=3:
        print("dùng: anomaly.py <file.csv> <tên_cột_số>"); return 2
    values,skipped=read_column(argv[1],argv[2])
    out=analyze(values); out["skipped_non_numeric"]=skipped; out["column"]=argv[2]
    print(json.dumps(out,ensure_ascii=False,indent=2)); return 0
if __name__=="__main__": sys.exit(main(sys.argv))
