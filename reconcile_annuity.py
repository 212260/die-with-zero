"""Strict reconciliation of annuitization shares: only lines containing the Chinese words for "annuity", "alpha" or "buy all"; numbers are checked only against the *_fixalpha.txt outputs (after the alpha fix).
Numbers that do not match fixalpha but do match other old outputs are listed as "suspected old values".
Usage: python -X utf8 reconcile_annuity.py report_export.txt"""
import re, sys, glob, bisect

def load(files):
    s = set()
    for f in files:
        for m in re.finditer(r"\d+(?:\.\d+)?", open(f, encoding="utf8", errors="ignore").read()):
            s.add(float(m.group()))
    return sorted(s)

fix = load(glob.glob("run_*fixalpha*.txt"))
oth = load([f for f in glob.glob("run_*.txt") if "fixalpha" not in f])

def has(arr, v, d):
    h = 0.5 * 10 ** (-d) + 1e-9
    for sc in (1, 100):
        lo = bisect.bisect_left(arr, (v - h) / sc); hi = bisect.bisect_right(arr, (v + h) / sc)
        for c in arr[lo:hi]:
            if abs(round(c * sc, d) - v) < 1e-9 or abs(c * sc - v) <= h: return True
    return False

rep = open(sys.argv[1], encoding="utf8").read()
KEY = re.compile(r"年金|alpha|全買")
sec = "前言"; tot = ok = 0; stale = {}; none = {}
for line in rep.split("\n"):
    m = re.match(r"^(\d+(?:\.\d+)?)\s", line)
    if m and len(line) < 60: sec = line.strip()
    if not KEY.search(line): continue
    for m in re.finditer(r"(?<![\d.])([-+]?\d+(?:\.\d+)?)\s*(%|個百分點)?", line):
        s, unit = m.group(1), m.group(2)
        d = len(s.split(".")[1]) if "." in s else 0
        if d == 0 and (not unit or abs(float(s)) < 2): continue
        v = abs(float(s)); tot += 1; t = s + (unit or "")
        if has(fix, v, d): ok += 1
        elif has(oth, v, d): stale.setdefault(sec, []).append(t)
        else: none.setdefault(sec, []).append(t)
print(f"年金相關行共 {tot} 個數字：對得上 fixalpha {ok}（{ok/tot:.1%}）；只對得上舊輸出（疑似舊值）{sum(map(len, stale.values()))}；完全對不上 {sum(map(len, none.values()))}")
for k, v in stale.items(): print(f"\n[疑似舊值][{k}]", " ".join(v))
for k, v in none.items(): print(f"\n[完全對不上][{k}]", " ".join(v))
