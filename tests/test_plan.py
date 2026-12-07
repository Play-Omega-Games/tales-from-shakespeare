"""Offline checks for plans/tales-from-shakespeare.json. Run from the repo root: python3 tests/test_plan.py
Needs src/pg1286.txt (python3 scripts/build.py --fetch downloads it)."""
import json, re, sys, pathlib
ROOT = pathlib.Path(__file__).resolve().parent.parent
plan = json.loads((ROOT / "plans" / "tales-from-shakespeare.json").read_text(encoding="utf-8"))
std = json.loads((ROOT / "plans" / "standards.json").read_text(encoding="utf-8"))
src = (ROOT / "src" / "pg1286.txt").read_text(encoding="utf-8").replace("\r\n", "\n")
SK = [p for p in (ROOT.parent / "skills").rglob("SKILL.md")] if (ROOT.parent / "skills").exists() else []
res = []
def ck(name, ok, detail=""):
    res.append((name, bool(ok), detail))

meta, tales, parts, orders = plan["meta"], plan["tales"], plan["parts"], plan["orders"]
byid = {p["id"]: p for p in parts}
ck("20 tales, 40 parts", len(tales) == 20 and len(parts) == 40)
ck("rights marking recorded as on the Gutenberg record", meta["book"]["rights"] == "Public domain in the USA." and meta["book"]["gutenberg"] == 1286)
body = src[src.index("*** START OF"):src.index("*** END OF")]
for t in tales:
    ps = [byid[i] for i in t["parts"]]
    ck("%s: two parts in order" % t["id"], [p["part"] for p in ps] == [1, 2] and ps[1]["tale_ends"] and not ps[0]["tale_ends"])
    whole = "\n\n".join(p["text"] for p in ps)
    ck("%s: both parts together appear word for word in the book" % t["id"], whole in body)
    pre = body.rindex("\nPREFACE\n")
    start = body.index("\n" + t["caps"] + "\n", pre) + 1
    nxt = [body.index("\n" + x["caps"] + "\n", start) + 1 for x in tales if x["no"] == t["no"] + 1]
    seg = body[start + len(t["caps"]):(nxt[0] if nxt else len(body))].strip()
    ck("%s: nothing dropped between the title and the next tale" % t["id"], re.sub(r"\s+", " ", seg) == re.sub(r"\s+", " ", whole))
    ck("%s: split at a paragraph break" % t["id"], not ps[0]["text"].endswith("\n") and not ps[1]["text"].startswith("\n"))
    ck("%s: who's who has 4 to 6 entries, voices 3 or 4 names" % t["id"], 4 <= len(t["who"]) <= 6 and 3 <= len(t["voices"]) <= 4)
    ck("%s: big question for both bands" % t["id"], t["big"].get("8to10") and t["big"].get("11to13"))
    if t["line"]:
        ck("%s: Shakespeare line is word for word in its part" % t["id"], t["line"]["text"] in " ".join(byid[t["parts"][t["line"]["part"] - 1]]["text"].split()))
    ck("%s: words and minutes" % t["id"], t["words"] == sum(p["words"] for p in ps) and t["minutes"] == max(5, round(t["words"] / 150)))
for p in parts:
    c = p["content"]
    ck("%s: medium and high carry a note, only high a skip summary" % p["id"], (c["severity"] in ("medium", "high")) == bool(c["note"]) and (c["severity"] == "high") == bool(c["skip_summary"]))
    ck("%s: every paragraph fits a 3,800-character message" % p["id"], max(len(x) for x in p["text"].split("\n\n")) <= 3800)
    ck("%s: minutes = words / 150" % p["id"], p["minutes"] == max(5, round(p["words"] / 150)) and p["words"] == len(p["text"].split()))
    ck("%s: standards tags" % p["id"], set(p["standards"]) == ({"RL.4.3", "RL.6.3"} | ({"RL.4.2", "RL.6.2"} if p["tale_ends"] else set())))
ids = [t["id"] for t in tales]
for k in ("best_known", "comedies_first", "tragedies_first", "mixed"):
    ck("order %s lists all 20 tales once" % k, sorted(orders[k]) == sorted(ids))
ck("comedies first starts with comedies", all(next(t for t in tales if t["id"] == i)["kind"] == "comedy" for i in orders["comedies_first"][:14]))
ck("mixed alternates for the first 12", [next(t for t in tales if t["id"] == i)["kind"] for i in orders["mixed"][:12]] == ["comedy", "tragedy"] * 6)
sev = meta["severity_counts"]
ck("severity counts match the parts", sum(sev.values()) == 40 and sev == {s: sum(p["content"]["severity"] == s for p in parts) for s in sev})
codes = {s["code"] for s in std["standards"]}
ck("every tag has standards text", {c for p in parts for c in p["standards"]} <= codes and all(s["text"] and s["source"] for s in std["standards"]))
ck("attribution notice present", std["meta"]["attribution"].startswith("© Copyright 2010. National Governors Association"))
ck("next shelf: Sonnet a Day first, every bot linked", meta["next_shelf"][0]["name"] == "Sonnet a Day" and all(n["link"] for n in meta["next_shelf"]))
our = json.dumps([meta, [{k: t[k] for k in ("who", "big")} for t in tales], [p["content"] for p in parts]], ensure_ascii=False)
ck("no em dashes or ' -- ' in our own words", "\u2014" not in our and " -- " not in our)
# the skills quote numbers from the plan; keep them in step
if SK:
    gs = next(p for p in SK if "getting-started" in str(p)).read_text(encoding="utf-8")
    hi, md = sev.get("high", 0), sev.get("medium", 0)
    ck("skill: hardest parts count matches the plan", ("The %d hardest parts" % hi) in gs and ("the %d high parts" % hi) in gs and ("%d more get a short note" % md) in gs)
    ck("skill: 14 comedies and 6 tragedies", "14 with happy endings" in gs and "6 tragedies" in gs and meta["comedies"] == 14 and meta["tragedies"] == 6)
    lo, hi2 = meta["tale_minutes_range"]; plo, phi = meta["minutes_range"]
    ck("skill: sitting lengths match the plan (rounded to 5)", "about 25 to 45 minutes" in gs and "about 10 to 25" in gs and 25 <= lo and hi2 <= 45 and 10 <= plo and phi <= 25, (lo, hi2, plo, phi))
    ck("skill: 40 weeks in two parts, 20 whole", "all 20 tales take 40 weeks; whole tales take 20 weeks" in gs)
    ck("skill: best known first opens with the plan's first four", all(next(t for t in tales if t["id"] == i)["title"] in gs.split("Best known first starts with")[1].split(".")[0] for i in orders["best_known"][:4]))
    ck("skill: card 3a plays are in the book", all(any(t["title"] == b for t in tales) for b in ["A Midsummer Night's Dream", "Romeo and Juliet", "The Tempest", "Macbeth", "Twelfth Night"]))
    for p in SK:
        t = p.read_text(encoding="utf-8")
        ck("skill %s: no em dash" % p.parent.name, "\u2014" not in t and " -- " not in t)
        ck("skill %s: contact line" % p.parent.name, "Questions or ideas? Contact Omega Games at john@playomega.games." in t)
fails = [r for r in res if not r[1]]
for r in fails:
    print("FAIL", r[0], r[2])
print("%d of %d checks passed" % (len(res) - len(fails), len(res)))
sys.exit(1 if fails else 0)
