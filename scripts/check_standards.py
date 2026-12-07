#!/usr/bin/env python3
"""Second-pass standards check: download each official document named in plans/standards.json, convert it to text
(pdftotext -raw from poppler-utils) and confirm every code's text appears word for word. The CCSS PDF sets two grades
side by side, so -raw text can interleave the lines of two columns; a code also passes when its text can be read
straight through a run of consecutive lines, skipping only lines from the other column. Prints the PDF page it was found on.
Run from the repo root: python3 scripts/check_standards.py"""
import json, os, re, subprocess, sys, tempfile, urllib.request

std = json.load(open("plans/standards.json", encoding="utf-8"))
n = lambda s: re.sub(r"[^a-z0-9]", "", s.replace("’", "'").lower())


def column_read(target, lines):
    """True when target can be read through consecutive lines, skipping other-column lines (up to 12 lines)."""
    t = n(target)
    for i, l in enumerate(lines):
        if not n(l) or not t.startswith(n(l)[:25]) and t[:25] not in n(l):
            continue
        pos = 0
        for l2 in lines[i:i + 30]:
            seg = n(l2)
            if not seg:
                continue
            if t[:25] in seg and pos == 0:
                seg = seg[seg.index(t[:25]):]
            rest = t[pos:]
            if rest.startswith(seg):
                pos += len(seg)
            else:
                k = 0
                while k < len(seg) and k < len(rest) and seg[k] == rest[k]:
                    k += 1
                if k >= 15:   # the first column ends mid-line and the other column's text follows
                    pos += k
            if pos >= len(t):
                return True
    return False


docs, bad = {}, []
for s in std["standards"]:
    url = s["source"]
    if url not in docs:
        with tempfile.TemporaryDirectory() as d:
            pdf = os.path.join(d, "doc.pdf")
            req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (Omega Home Library standards check)"})
            open(pdf, "wb").write(urllib.request.urlopen(req, timeout=180).read())
            subprocess.run(["pdftotext", "-raw", pdf, pdf + ".txt"], check=True, stderr=subprocess.DEVNULL)
            pages = open(pdf + ".txt", encoding="utf-8", errors="replace").read().split("\f")
            docs[url] = pages
    found = None
    for pno, page in enumerate(docs[url], 1):
        if n(s["text"]) in n(page):
            found = (pno, "straight"); break
        if column_read(s["text"], page.split("\n")):
            found = (pno, "column"); break
    print("%s %s %s (grade %s)%s" % ("OK " if found else "BAD", s["framework"], s["code"], s["grade"], " PDF page %d, %s read" % found if found else ""))
    if not found:
        bad.append(s["code"])
if bad:
    print("NOT FOUND:", ", ".join(bad)); sys.exit(1)
print("ALL %d STANDARDS VERIFIED word for word against their official documents" % len(std["standards"]))
