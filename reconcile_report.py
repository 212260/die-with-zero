"""報告數字自動對帳：把報告文字裡的百分比／小數逐一對照 run_*.txt 輸出檔；對不上的列出（依章節）。
用法：python -X utf8 reconcile_report.py report_export.txt"""
import re, sys, glob
rep = open(sys.argv[1], encoding="utf8").read()
corp = []
for f in glob.glob("run_*.txt"):
    corp.append(open(f, encoding="utf8", errors="ignore").read())
nums = set()
for t in corp:
    for m in re.finditer(r"[-+]?\d+(?:\.\d+)?", t):
        s = m.group(); nums.add(float(s))
arr = sorted({abs(x) for x in nums})
import bisect
def has(v, d):
    # 輸出檔有沒有任何數 c 使 round(c,d)==v（也試 c*100，因為輸出可能是小數）
    h = 0.5 * 10 ** (-d) + 1e-9
    for scale in (1, 100):
        lo = bisect.bisect_left(arr, (v - h) / scale); hi = bisect.bisect_right(arr, (v + h) / scale)
        for c in arr[lo:hi]:
            if abs(round(c * scale, d) - v) < 1e-9 or abs(c * scale - v) <= h: return True
    return False
from reconcile_common import load_allow, strip_refs
allow = load_allow(); skipped = 0
sec = "前言"; bad = {}; tot = 0; ok = 0
for line in rep.split("\n"):
    m = re.match(r"^(\d+(?:\.\d+)?)\s", line)
    if m and len(line) < 60: sec = line.strip()
    for m in re.finditer(r"(?<![\d.])([-+]?\d+(?:\.\d+)?)\s*(%|個百分點)?", strip_refs(line)):
        s, unit = m.group(1), m.group(2)
        if s.lstrip("+-") in allow: skipped += 1; continue      # 白名單（外部輸入、推導值、章節編號）
        d = len(s.split(".")[1]) if "." in s else 0
        if d == 0 and not unit: continue          # 純整數（年齡、年數）跳過
        if d == 0 and abs(float(s)) < 2: continue
        v = abs(float(s)); tot += 1
        if has(v, d): ok += 1
        else: bad.setdefault(sec, []).append(s + (unit or ""))
print(f"檢查 {tot} 個數字（另有白名單／章節引用略過 {skipped}），對得上輸出檔 {ok}（{ok/tot:.1%}），對不上 {tot-ok}")
for k, v in bad.items(): print(f"\n[{k}] {len(v)} 個：", " ".join(v[:60]))
