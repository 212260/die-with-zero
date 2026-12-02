"""Bind each report table row to an output file: every numeric cell of a table row must be found within consecutive WIN lines of the same output file.
Output: terminal summary + cell_binding.csv (section, table number, row label, number, bound file:line).
Usage: python -X utf8 reconcile_cells.py report_export.md [WIN=12]"""
import re, sys, glob, csv, os

WIN = int(sys.argv[2]) if len(sys.argv) > 2 else 12
NUMRE = re.compile(r"\d+(?:\.\d+)?")
from reconcile_common import load_allow
ALLOW = set(load_allow())


def keys_of(line):
    ks = {}
    for m in NUMRE.finditer(line):
        s = m.group(); c = float(s)
        for sc in (1, 100):
            for d in range(0, 6):
                ks.setdefault((d, round(c * sc, d)), m.start())
    return ks


files = {}
for f in sorted(glob.glob("run_*.txt")):
    txt = open(f, encoding="utf8", errors="ignore").read().split("\n")
    files[f] = [keys_of(l) for l in txt]


def find(tok, d):
    """Return a list of candidate (file, line) pairs (at most 400)"""
    out = []
    for f, ls in files.items():
        for i, ks in enumerate(ls):
            if (d, tok) in ks:
                out.append((f, i))
    return out


def tokens(row_cells):
    toks = []
    for ci, cell in enumerate(row_cells):
        if ci == 0 and len(row_cells) > 1: continue       # the first column is the row label (scenario description) and need not be bound
        c = re.sub(r"第\s*[\d.,、–\- 與及]+\s*[節章]", "", cell)           # section references
        c = re.sub(r"\d{4}\s*[–\-~至]\s*\d{4}", "", c)                      # year ranges
        for m in re.finditer(r"(?<![\d.])(\d+(?:\.\d+)?)\s*(%|個百分點)?", c):
            s, u = m.group(1), m.group(2)
            d = len(s.split(".")[1]) if "." in s else 0
            if d == 0 and (not u or float(s) < 2): continue
            if s in ALLOW: continue                                          # allow list (external inputs, derived values)
            toks.append((ci, s + (u or ""), round(float(s), d), d))
    return toks


rep = open(sys.argv[1], encoding="utf8").read().split("\n")
sec = "前言"; tables = []; cur = []
for l in rep:
    if l.startswith("#"): sec = l.lstrip("# ").strip()[:40]
    if l.startswith("|"):
        cur.append((sec, l))
    elif cur:
        tables.append(cur); cur = []

rows_total = rows_full = rows_part = rows_none = cells = cells_bound = cells_far = 0
bad = []
out = open("cell_binding.csv", "w", encoding="utf-8-sig", newline="")
w = csv.writer(out); w.writerow(["章節", "表", "列標籤", "數字", "綁定", "狀態"])
for ti, tb in enumerate(tables, 1):
    for sec, l in tb:
        cs = [x.strip() for x in l.strip().strip("|").split("|")]
        if all(re.fullmatch(r":?-+:?", x) for x in cs): continue
        toks = tokens(cs)
        if not toks: continue
        rows_total += 1; cells += len(toks)
        # candidate window: centered on the matching line of each token
        cand = {}
        for ci, s, v, d in toks:
            for f, i in find(v, d):
                cand.setdefault(f, set()).add(i)
        best = (0, None, None, [])
        for f, idxs in cand.items():
            ls = files[f]
            for a in sorted({max(0, i - WIN + 1) for i in idxs}):
                hit = []
                for ci, s, v, d in toks:
                    ln = next((j for j in range(a, min(a + WIN, len(ls))) if (d, v) in ls[j]), None)
                    hit.append(ln)
                n = sum(h is not None for h in hit)
                if n > best[0]: best = (n, f, a, hit)
        n, f, a, hit = best
        label = cs[0][:30]
        if n == len(toks):
            rows_full += 1; cells_bound += n; st = "綁定"
        elif n > 0:
            rows_part += 1; cells_bound += n; st = "部分"
        else:
            rows_none += 1; st = "無"
        miss = []
        for (ci, s, v, d), h in zip(toks, hit if f else [None] * len(toks)):
            if h is not None:
                w.writerow([sec, ti, label, s, f"{f}:{h+1}", "視窗內"]); continue
            # elsewhere in the same file: find the line nearest to the window in the best file
            near = None
            if f:
                cands = [j for j, ks in enumerate(files[f]) if (d, v) in ks]
                if cands: near = min(cands, key=lambda j: abs(j - a))
            if near is not None:
                w.writerow([sec, ti, label, s, f"{f}:{near+1}", "同檔他處"]); cells_far += 1
            else:
                w.writerow([sec, ti, label, s, "", "未綁定"]); miss.append(s)
        if miss:
            bad.append((sec, ti, label, st, f, miss, len(toks)))
out.close()
print(f"表格 {len(tables)} 個、含數值的列 {rows_total}、數值格 {cells}")
print(f"整列綁定到同一輸出檔的 {WIN} 行內：{rows_full} 列（{rows_full/rows_total:.1%}）；部分 {rows_part}；完全無 {rows_none}")
print(f"數值格綁定 視窗內 {cells_bound}/{cells}（{cells_bound/cells:.1%}）；同檔他處 {cells_far}；未綁定 {cells-cells_bound-cells_far}；明細見 cell_binding.csv\n")
cur = None
for sec, ti, label, st, f, miss, n in bad:
    if (sec, ti) != cur:
        print(f"\n[{sec}] 表{ti}"); cur = (sec, ti)
    print(f"  {st}｜{label}｜缺 {' '.join(miss)}（共 {n}）｜最佳 {f or '-'}")
