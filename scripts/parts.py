"""Split each tale into two read-aloud parts at a paragraph break, word for word. The break is the paragraph
boundary nearest the middle of the tale by words, unless curation/splits.tsv names the paragraph that starts part 2
(a scene change chosen by a person after reading both halves)."""
import csv, pathlib
ROOT = pathlib.Path(__file__).resolve().parent.parent


def overrides():
    p = ROOT / "curation" / "splits.tsv"
    out = {}
    if p.exists():
        for r in csv.DictReader(p.open(encoding="utf-8"), delimiter="\t"):
            out[int(r["tale_no"])] = r["part2_starts"]
    return out


def split(no, paras):
    words = [len(p.split()) for p in paras]
    total = sum(words)
    ov = overrides().get(no)
    if ov:
        hits = [i for i, p in enumerate(paras) if p.startswith(ov)]
        assert len(hits) == 1, (no, ov, hits)
        k = hits[0]
    else:
        best, k, run = None, 1, 0
        for i in range(1, len(paras)):
            run += words[i - 1]
            d = abs(run - total / 2)
            if best is None or d < best:
                best, k = d, i
    return paras[:k], paras[k:]
