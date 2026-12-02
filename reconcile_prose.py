"""Bind each sentence of the body text: can the numbers in each sentence be found within the WIN lines of the same output file?
Grades: bound (all within the window in the same file) / same file (same file but outside the window) / cross-file (all found but split across several files) / missing (a number appears in no output file).
The allow list (reconcile_allow.txt) and "Section x.y" references are not counted. Outputs prose_binding.csv.
Usage: python -X utf8 reconcile_prose.py report_export.md [WIN=12]"""
import re, sys, csv
from collections import defaultdict
from reconcile_common import load_allow, load_files, numtokens

WIN = int(sys.argv[2]) if len(sys.argv) > 2 else 12
allow = load_allow(); files = load_files()
idx = defaultdict(list)
for f, ls in files.items():
    for i, ks in enumerate(ls):
        for k in ks: idx[k].append((f, i))

sec = "前言"; sents = []
for line in open(sys.argv[1], encoding="utf8").read().split("\n"):
    if line.startswith("#"): sec = line.lstrip("# ").strip()[:40]; continue
    if line.startswith("|") or not line.strip(): continue
    for s in re.split(r"(?<=[。；！？])", line):
        if s.strip(): sents.append((sec, s.strip()))

cnt = defaultdict(int); rows = []; res = defaultdict(list)
for sec, s in sents:
    toks = [t for t in numtokens(s) if t[0].rstrip("%") not in allow]
    if not toks: continue
    cand = defaultdict(set); anywhere = [bool(idx.get((d, v))) for _, v, d in toks]
    for _, v, d in toks:
        for f, i in idx.get((d, v), []): cand[f].add(i)
    best = (0, None)
    for f, ii in cand.items():
        ls = files[f]
        for a in {max(0, i - WIN + 1) for i in ii}:
            n = sum(any((d, v) in ls[j] for j in range(a, min(a + WIN, len(ls)))) for _, v, d in toks)
            if n > best[0]: best = (n, f)
    onefile = any(all((d, v) in {k for l in files[f] for k in l} for _, v, d in toks) for f in cand) if cand else False
    if not all(anywhere): st = "缺"
    elif best[0] == len(toks): st = "綁定"
    elif onefile: st = "同檔"
    else: st = "跨檔"
    cnt[st] += 1
    miss = [t for t, a in zip((x[0] for x in toks), anywhere) if not a]
    rows.append((sec, st, best[1] or "", " ".join(x[0] for x in toks), s[:80]))
    if st == "缺": res[sec].append((miss, s[:70]))

with open("prose_binding.csv", "w", encoding="utf-8-sig", newline="") as fh:
    w = csv.writer(fh); w.writerow(["章節", "狀態", "最佳檔", "數字", "句子"]); w.writerows(rows)
tot = sum(cnt.values())
print(f"含數字的句子 {tot}：" + "；".join(f"{k} {cnt[k]}（{cnt[k]/tot:.1%}）" for k in ("綁定", "同檔", "跨檔", "缺")))
for sec, L in res.items():
    print(f"\n[{sec}]")
    for miss, s in L: print("  缺", " ".join(miss), "｜", s)
