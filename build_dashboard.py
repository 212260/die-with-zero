"""Inlines dashboard/data.js, defaults.js, engine.js, pool.js, params.js, app.js into one self-contained dashboard/dwz_dashboard.html (open it offline by double-click).
Also renders docs/ntd_dashboard_manual.md (stdlib-only mini markdown converter, so CI needs no extra package) into the page's manual dialog."""
import os, re, html
ROOT = os.path.dirname(os.path.abspath(__file__))
D = os.path.join(ROOT, "dashboard")
rd = lambda n: open(os.path.join(D, n), encoding="utf-8").read()


def inline(t):
    t = html.escape(t, quote=False)
    codes = []
    def keep(m):
        codes.append("<code>" + m.group(1) + "</code>")
        return "\u0000%d\u0000" % (len(codes) - 1)
    t = re.sub(r"`([^`]+)`", keep, t)
    t = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", t)
    t = re.sub(r"\u0000(\d+)\u0000", lambda m: codes[int(m.group(1))], t)
    return t


LI = re.compile(r"^(\s*)([-*]|\d+\.)\s+(.*)$")


def render_list(lines, i):
    """Render consecutive list lines starting at i; returns (html, next_i). Nesting by indent."""
    out, stack = [], []  # stack of (indent, tag)
    while i < len(lines):
        m = LI.match(lines[i])
        if not m:
            break
        ind, mark, text = len(m.group(1)), m.group(2), m.group(3)
        tag = "ol" if mark[0].isdigit() else "ul"
        while stack and ind < stack[-1][0]:
            out.append("</li></%s>" % stack.pop()[1])
        if stack and ind == stack[-1][0]:
            out.append("</li>")
        elif not stack or ind > stack[-1][0]:
            out.append("<%s>" % tag)
            stack.append((ind, tag))
        out.append("<li>" + inline(text))
        i += 1
    while stack:
        out.append("</li></%s>" % stack.pop()[1])
    return "".join(out), i


def md_to_html(md):
    lines = md.replace("\r\n", "\n").split("\n")
    out, toc, i = [], [], 0
    while i < len(lines):
        ln = lines[i]
        if not ln.strip():
            i += 1
            continue
        m = re.match(r"^(#{1,4})\s+(.*)$", ln)
        if m:
            n, text = len(m.group(1)), m.group(2)
            hid = "mn%d" % (len(toc) + 1)
            if n == 2:
                toc.append((hid, text))
            out.append('<h%d id="%s">%s</h%d>' % (n + 1, hid, inline(text), n + 1))
            i += 1
        elif ln.startswith(">"):
            buf = []
            while i < len(lines) and lines[i].startswith(">"):
                buf.append(lines[i][1:].strip()); i += 1
            out.append("<blockquote>" + inline(" ".join(buf)) + "</blockquote>")
        elif ln.strip() == "---":
            out.append("<hr>"); i += 1
        elif ln.startswith("|"):
            rows = []
            while i < len(lines) and lines[i].startswith("|"):
                rows.append([c.strip() for c in lines[i].strip().strip("|").split("|")]); i += 1
            head, body = rows[0], [r for r in rows[2:]]
            out.append("<div class=\"scroll\"><table><tr>" + "".join("<th>%s</th>" % inline(c) for c in head) + "</tr>" +
                       "".join("<tr>" + "".join("<td>%s</td>" % inline(c) for c in r) + "</tr>" for r in body) + "</table></div>")
        elif LI.match(ln):
            h, i = render_list(lines, i)
            out.append(h)
        else:
            buf = []
            while i < len(lines) and lines[i].strip() and not lines[i].startswith(("#", ">", "|")) and lines[i].strip() != "---" and not LI.match(lines[i]):
                buf.append(inline(lines[i].strip())); i += 1
            out.append("<p>" + "<br>".join(buf) + "</p>")
    return "\n".join(out), toc


def manual_block():
    p = os.path.join(ROOT, "docs", "ntd_dashboard_manual.md")
    body, toc = md_to_html(open(p, encoding="utf-8").read())
    nav = "".join('<a href="#%s" data-mn="%s">%s</a>' % (h, h, html.escape(t, quote=False)) for h, t in toc)
    return ('<dialog id="manualDlg" aria-label="使用說明書"><div class="mbar"><b>使用說明書</b>'
            '<button id="manualClose" class="primary" aria-label="關閉說明書">關閉（Esc）</button></div>'
            '<nav class="mnav" aria-label="說明書目錄">' + nav + '</nav><div class="mbody" id="manualBody">' + body + '</div></dialog>')


h = rd("index.html")
h = h.replace("<!--MANUAL-->", manual_block())
for n in ("data.js", "defaults.js", "engine.js", "pool.js", "params.js", "app.js"):
    h = h.replace(f'<script src="{n}"></script>', "<script>\n" + rd(n) + "\n</script>")
open(os.path.join(D, "dwz_dashboard.html"), "w", encoding="utf-8").write(h)
print("wrote dashboard/dwz_dashboard.html", len(h) // 1024, "KB")
