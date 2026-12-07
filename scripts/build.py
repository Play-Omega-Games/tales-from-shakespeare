"""Build plans/tales-from-shakespeare.json and plans/standards.json from the public domain book and the curation files.
Run: python3 scripts/build.py [--fetch]   (--fetch downloads the book into ./src first; standard library only)
Source: Tales from Shakespeare, Charles and Mary Lamb (1807), Project Gutenberg #1286, marked "Public domain in the USA."
Story text is copied word for word, line breaks included. Who's who, voices, questions and notes are by Omega Games."""
import csv, json, pathlib, sys, urllib.request, datetime
ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
import parse as P
from parts import split

ORDERS = {
    "best_known": [2, 17, 1, 10, 15, 18, 7, 4, 5, 9, 13, 19, 3, 12, 6, 8, 11, 14, 20, 16],
}
SHELF = [
    {"name": "Sonnet a Day", "shelf": "Scholar Shelf", "link": "https://x.ai/bot/NwixIgbYNYR5oxSHDcrC8",
     "why": "One Shakespeare sonnet a day, with a plain-English paraphrase and a line to learn.",
     "when": "after a few tales, when your reader likes Shakespeare's own words"},
    {"name": "Myths and Legends", "shelf": "Story Shelf", "link": "https://x.ai/bot/bg0jtMZu0_laBfFszbXTX",
     "why": "The great Greek and Norse myths read aloud, for ages 7 to 12.",
     "when": "any week, on the nights between tales"},
    {"name": "Great Books: Reading Paths", "shelf": "Scholar Shelf", "link": "https://x.ai/bot/k232Uq3GOPgOdh63JWIWp",
     "why": "Guided reading paths through the great books, for older readers and grown-ups.",
     "when": "around age 13, when your reader wants the plays themselves"},
]
STANDARDS = [
    ("RL.4.3", "4", "8 to 10", 12, "whoAndWhy", "Describe in depth a character, setting, or event in a story or drama, drawing on specific details in the text (e.g., a character’s thoughts, words, or actions)."),
    ("RL.4.2", "4", "8 to 10", 12, "bigQuestion", "Determine a theme of a story, drama, or poem from details in the text; summarize the text."),
    ("RL.6.3", "6", "11 to 13", 47, "whoAndWhy", "Describe how a particular story’s or drama’s plot unfolds in a series of episodes as well as how the characters respond or change as the plot moves toward a resolution."),
    ("RL.6.2", "6", "11 to 13", 47, "bigQuestion", "Determine a theme or central idea of a text and how it is conveyed through particular details; provide a summary of the text distinct from personal opinions or judgments."),
]
STD_URL = "https://www.cde.ca.gov/be/st/ss/documents/finalelaccssstandards.pdf"
ACTIVITIES = {
    "whoAndWhy": "Talk it over after every part: tell it back and say why a character acted as they did, using the who's-who card",
    "bigQuestion": "When a tale ends: the big question about what the tale seems to say, with a detail that shows it and a short summary",
}


def fetch():
    (ROOT / "src").mkdir(exist_ok=True)
    req = urllib.request.Request(P.URL, headers={"User-Agent": "Mozilla/5.0 (tales-from-shakespeare build)"})
    data = urllib.request.urlopen(req, timeout=120).read()
    assert b"Tales from Shakespeare" in data[:3000], "unexpected download"
    P.SRC.write_bytes(data)


def minutes(w):
    return max(5, round(w / 150))


def build():
    tales_cur = json.loads((ROOT / "curation" / "tales.json").read_text(encoding="utf-8"))
    content = {r["id"]: r for r in csv.DictReader((ROOT / "curation" / "content.tsv").open(encoding="utf-8"), delimiter="\t")}
    tales, parts = [], []
    for n, t in enumerate(P.parse(), 1):
        cur = tales_cur[str(n)]
        halves = split(n, t["paragraphs"])
        tid = "tfs-%02d" % n
        ids = []
        for k, paras in enumerate(halves, 1):
            pid = "%s-%d" % (tid, k)
            text = "\n\n".join(paras)
            w = len(text.split())
            c = content[pid]
            sev = c["severity"]
            assert sev in ("none", "low", "medium", "high"), pid
            assert (sev in ("medium", "high")) == bool(c["note"]), pid
            assert (sev == "high") == bool(c["skip_summary"]), pid
            parts.append({"id": pid, "tale_no": n, "tale": cur["title"], "part": k, "parts": 2, "words": w, "minutes": minutes(w),
                          "text": text, "tale_ends": k == 2,
                          "content": {"severity": sev, "note": c["note"] or None, "skip_summary": c["skip_summary"] or None},
                          "source": P.URL,
                          "standards": ["RL.4.3", "RL.6.3"] + (["RL.4.2", "RL.6.2"] if k == 2 else [])})
            ids.append(pid)
        tw = sum(len(h.split()) for hp in halves for h in hp)
        line = None
        if cur["line"]:
            norm = lambda s: " ".join(s.split())
            where = [k for k, hp in enumerate(halves, 1) if cur["line"] in norm("\n\n".join(hp))]
            assert where, (n, cur["line"])
            line = {"text": cur["line"], "part": where[0]}
        tales.append({"id": tid, "no": n, "title": cur["title"], "caps": t["caps"], "kind": cur["kind"], "words": tw, "minutes": minutes(tw),
                      "who": [{"name": a, "line": b} for a, b in cur["who"]], "voices": cur["voices"], "line": line,
                      "big": cur["big"], "parts": ids})
    com = [t["no"] for t in tales if t["kind"] == "comedy"]
    tra = [t["no"] for t in tales if t["kind"] == "tragedy"]
    mixed = []
    for i in range(max(len(com), len(tra))):
        mixed += com[i:i + 1] + tra[i:i + 1]
    orders = {"best_known": ORDERS["best_known"], "comedies_first": com + tra, "tragedies_first": tra + com, "mixed": mixed}
    for k, v in orders.items():
        assert sorted(v) == list(range(1, 21)), k
    orders = {k: ["tfs-%02d" % n for n in v] for k, v in orders.items()}
    sev = {}
    for p in parts:
        sev[p["content"]["severity"]] = sev.get(p["content"]["severity"], 0) + 1
    meta = {
        "name": "Tales from Shakespeare", "series": "Omega Home Library: Story Shelf", "ages": "8 to 13", "version": 1,
        "built": datetime.date.today().isoformat(),
        "book": {"title": "Tales from Shakespeare", "authors": "Charles Lamb and Mary Lamb", "year": 1807, "gutenberg": 1286,
                 "rights": "Public domain in the USA.", "rights_checked": "2026-12-07", "source": P.URL},
        "tales": 20, "parts_total": len(parts), "comedies": len(com), "tragedies": len(tra),
        "minutes_range": [min(p["minutes"] for p in parts), max(p["minutes"] for p in parts)],
        "tale_minutes_range": [min(t["minutes"] for t in tales), max(t["minutes"] for t in tales)],
        "severity_levels": {"none": "nothing flagged", "low": "a passing fight, scolding or sad moment",
                            "medium": "a grown-up note first, then the part", "high": "a grown-up note first, then the part waits for Read it; can be skipped with a one-line summary"},
        "severity_counts": sev, "activities": ACTIVITIES, "next_shelf": SHELF,
        "note": "Story text is word for word from Tales from Shakespeare by Charles and Mary Lamb (1807), public domain in the USA. Each tale is split once, at a paragraph break, into two parts. Who's who, reading voices, questions and grown-up notes are by Omega Games. The Shakespeare line for each tale is a phrase that appears word for word in the Lambs' text.",
    }
    plan = {"meta": meta, "orders": orders, "tales": tales, "parts": parts}
    std = {"meta": {"verified": "2026-12-07", "wording": "supports practice toward", "activities": ACTIVITIES,
                    "note": "Code text copied word for word from the official document named in source. Not accredited, and not a replacement for any state requirement.",
                    "attribution": "© Copyright 2010. National Governors Association Center for Best Practices and Council of Chief State School Officers. All rights reserved.",
                    "license": "Common Core State Standards public license (attribution required, quoted for reference)"},
           "standards": [{"code": c, "framework": "CCSS-ELA", "grade": g, "ages": a, "printed_page": pg, "activity": act, "text": tx, "source": STD_URL}
                         for c, g, a, pg, act, tx in STANDARDS]}
    (ROOT / "plans").mkdir(exist_ok=True)
    (ROOT / "plans" / "tales-from-shakespeare.json").write_text(json.dumps(plan, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    (ROOT / "plans" / "standards.json").write_text(json.dumps(std, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print("built %d tales, %d parts, severity %s, part minutes %s, tale minutes %s" % (len(tales), len(parts), sev, meta["minutes_range"], meta["tale_minutes_range"]))


if __name__ == "__main__":
    if "--fetch" in sys.argv:
        for i in range(3):
            try:
                fetch(); break
            except Exception as e:
                print("fetch failed:", e)
                if i == 2:
                    raise
    build()
