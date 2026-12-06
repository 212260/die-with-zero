"""Inlines dashboard/data.js, defaults.js, engine.js, params.js, app.js into one self-contained dashboard/dwz_dashboard.html (open it offline by double-click)."""
import os, re
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), "dashboard")
rd = lambda n: open(os.path.join(D, n), encoding="utf-8").read()
h = rd("index.html")
for n in ("data.js", "defaults.js", "engine.js", "pool.js", "params.js", "app.js"):
    h = h.replace(f'<script src="{n}"></script>', "<script>\n" + rd(n) + "\n</script>")
open(os.path.join(D, "dwz_dashboard.html"), "w", encoding="utf-8").write(h)
print("wrote dashboard/dwz_dashboard.html", len(h) // 1024, "KB")
