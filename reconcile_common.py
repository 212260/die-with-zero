"""Shared by the reconciliation scripts: stripping of section references, allow list, numeric-key index."""
import re, glob

REF = re.compile(r"第\s*[\d.,、–\- 與及到至]+\s*[節章]|\d+\.\d+\s*節|\d{4}\s*[–\-~至]\s*\d{4}")


def strip_refs(s):
    """Remove non-result numbers such as "Section 3.15", "Sections 3.17, 3.18" and "2004-2025" (as written in the Chinese report)"""
    return REF.sub("", s)


def load_allow(path="reconcile_allow.txt"):
    """Allow list: one `number  # reason` per line (external calibration inputs, derived values). Returns {number string (without %): reason}"""
    d = {}
    try:
        for ln in open(path, encoding="utf8"):
            ln = ln.strip()
            if not ln or ln.startswith("#"): continue
            tok, _, why = ln.partition("#")
            d[tok.strip().rstrip("%")] = why.strip()
    except FileNotFoundError:
        pass
    return d


def keys_of(line):
    ks = {}
    for m in re.finditer(r"\d+(?:\.\d+)?", line):
        c = float(m.group())
        for sc in (1, 100):
            for d in range(0, 6):
                ks.setdefault((d, round(c * sc, d)), m.start())
    return ks


def load_files(pattern="run_*.txt"):
    files = {}
    for f in sorted(glob.glob(pattern)):
        files[f] = [keys_of(l) for l in open(f, encoding="utf8", errors="ignore").read().split("\n")]
    return files


def numtokens(text):
    """Return [(string with unit, value, decimal places)]; skip pure integers without units, and integers < 2"""
    out = []
    for m in re.finditer(r"(?<![\d.])(\d+(?:\.\d+)?)\s*(%|個百分點)?", strip_refs(text)):
        s, u = m.group(1), m.group(2)
        d = len(s.split(".")[1]) if "." in s else 0
        if d == 0 and (not u or float(s) < 2): continue
        out.append((s + (u or ""), round(float(s), d), d))
    return out
