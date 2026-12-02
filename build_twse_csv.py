"""Assembles the monthly TWSE JSON downloads (capitalization-weighted total return index) into a month-end CSV"""
import json, glob, os, sys, csv, re
src, out = sys.argv[1], sys.argv[2]
rows, bad = [], []
for f in sorted(glob.glob(os.path.join(src, "twrr_*.json"))):
    ym = re.search(r"twrr_(\d{4})(\d{2})", f)
    try:
        j = json.load(open(f, encoding="utf-8"))
        last = j["data"][-1]
        roc_y, m, d = [int(x) for x in last[0].strip().split("/")]
        rows.append((f"{roc_y + 1911}-{m:02d}", f"{roc_y + 1911}-{m:02d}-{d:02d}", float(last[1].replace(",", ""))))
    except Exception as e:
        bad.append(ym.group(0) if ym else f)
with open(out, "w", newline="", encoding="utf-8") as fo:
    w = csv.writer(fo); w.writerow(["month", "last_trading_date", "index"])
    w.writerows(rows)
print("months ok:", len(rows), "first:", rows[0][:2] if rows else None, "last:", rows[-1][:2] if rows else None)
print("months without data:", bad)
