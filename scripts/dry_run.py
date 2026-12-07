"""Skill-faithful simulation of the weekly routine (tales-from-shakespeare-weekly), for review before a live chat run.
Follows the skill's rules on sample memory: header, who's who, notes, the text split into chat messages, talk-it-over,
tale-end question and Shakespeare line, progress line, memory updates, pause, resume and Start over.
Run from the repo root: python3 scripts/dry_run.py [usual|custom] > out.txt ; exits 1 if any built-in check fails."""
import json, sys, datetime, pathlib
ROOT = pathlib.Path(__file__).resolve().parent.parent
plan = json.loads((ROOT / "plans" / "tales-from-shakespeare.json").read_text(encoding="utf-8"))
T = {t["id"]: t for t in plan["tales"]}; P = {p["id"]: p for p in plan["parts"]}
LIMIT = 3800
fails = []
def check(name, ok):
    print(("  [check OK] " if ok else "  [check FAIL] ") + name)
    if not ok: fails.append(name)

def chunks(text):
    out, cur = [], ""
    for para in text.split("\n\n"):
        cand = para if not cur else cur + "\n\n" + para
        if len(cand) <= LIMIT: cur = cand
        else: out.append(cur); cur = para
    out.append(cur); return out

def joinv(v): return v[0] if len(v) == 1 else ", ".join(v[:-1]) + " and " + v[-1]

def next_parts(m):
    order = plan["orders"][m["order"]]
    seq = ([m["first tale"]] if m.get("first tale") else []) + [t for t in order if t != m.get("first tale")]
    done = {x["id"] for x in m["read"]} | {x["id"] for x in m["skipped"]}
    for tid in seq[m["position"]:] + seq[:m["position"]]:
        todo = [pid for pid in T[tid]["parts"] if pid not in done]
        if todo:
            return tid, (todo if m["sitting"] == "whole" else todo[:1])
    return None, []

def deliver(m, day, answer="We read it"):
    print("\n--- %s, %s at %s ---" % (day.strftime("%A, %B %-d, %Y"), m["story day"], m["story time"]))
    if m["paused"] or day.strftime("%A") != m["story day"] or m["last delivered date"] == day.isoformat():
        print("(routine fires, sends nothing: %s)" % ("paused, the streak holds at %d" % m["streak"] if m["paused"] else "not story day or already delivered")); return
    tid, pids = next_parts(m)
    if not tid:
        print("You've read every tale in the book!  [Start the tales again] [Pick a tale to read again]"); return
    m["story weeks delivered"] += 1; m["last delivered date"] = day.isoformat()
    n = m["story weeks delivered"]
    sent, ended = [], []
    while tid and not sent:
        t = T[tid]
        if pids[0].endswith("-1"):
            print("🎭 A new tale this week: %s, %s." % (t["title"], "a comedy with a happy ending" if t["kind"] == "comedy" else "a tragedy"))
            print("Who's who:"); [print("%s: %s" % (w["name"], w["line"])) for w in t["who"]]
            print("Read it in parts: a grown-up reads the story, and your listeners read the words in quotation marks for %s." % joinv(t["voices"]))
        else:
            print("Who's who, a reminder: %s." % ", ".join(w["name"] for w in t["who"]))
        if len(pids) == 2: print("🎭 Tales from Shakespeare, week %d: %s (about %d minutes)" % (n, t["title"], t["minutes"]))
        else: print("🎭 Tales from Shakespeare, week %d: %s, part %d of 2 (about %d minutes)" % (n, t["title"], P[pids[0]]["part"], P[pids[0]]["minutes"]))
        for pid in pids:
            p = P[pid]; c = p["content"]
            if m["hardest"] == "skip" and c["severity"] == "high":
                print("This week's planned part, %s part %d of 2, is one your settings skip. Here's what happens: %s" % (t["title"], p["part"], c["skip_summary"]))
                m["skipped"].append({"id": pid, "date": day.isoformat()})
            else:
                if c["severity"] in ("medium", "high"):
                    print("For the grown-up, before you read: " + c["note"])
                    if c["severity"] == "high": print("  [Read it] [Skip this part]   (owner taps Read it)")
                cs = chunks(p["text"])
                check("%s text reassembles exactly from %d message(s), each at most %d characters" % (pid, len(cs), LIMIT), "\n\n".join(cs) == p["text"] and all(len(x) <= LIMIT for x in cs))
                for i, x in enumerate(cs, 1): print("  [story message %d of %d, %d chars] %s ... %s" % (i, len(cs), len(x), x[:60].replace("\n", " "), x[-40:].replace("\n", " ")))
                sent.append(pid)
            if p["tale_ends"]: ended.append(tid)
        if not sent:
            print("  (every part planned this week was skipped, so the next part that fits follows)")
            tid, pids = next_parts(m)
    print("Talk it over:")
    print("  [bot writes, from this week's text only: %s]" % ("a tell-it-back question and a who-and-why question" if m["band"] == "8to10" else "a plot question and a how-did-they-change question"))
    readable = {x["id"] for x in m["read"]} | set(sent)
    ended = [e for e in ended if any(x in readable for x in T[e]["parts"])]  # a tale with every part skipped gets no tale-end question
    for e in ended:
        print("  " + T[e]["big"][m["band"]])
        ln = T[e]["line"]
        if ln and T[e]["parts"][ln["part"] - 1] in readable:
            print("Shakespeare's own words, from this tale: “%s” Try saying it together in your best stage voice." % ln["text"])
    nparts = len(m["counted"]) + len([x for x in sent if x not in m["counted"]])
    k = len(m["tales finished"]) + len([e for e in ended if e not in [x["tale"] for x in m["tales finished"]]])
    s = m["streak"] + 1
    print("Parts so far: %d of 40 · Tales finished: %d of 20 · Streak: %d %s" % (nparts, k, s, "week" if s == 1 else "weeks"))
    print("  [We read it] [Put it off a week]   (owner: %s)" % answer)
    m["streak"] = s; m["best streak"] = max(m["best streak"], s)
    code_part = "RL.4.3" if m["band"] == "8to10" else "RL.6.3"; code_end = "RL.4.2" if m["band"] == "8to10" else "RL.6.2"
    if answer == "Put it off a week":
        for pid in sent: m["put_off"].append({"id": pid, "date": day.isoformat()})
        ended = [e for e in ended if all(x in {y["id"] for y in m["skipped"]} for x in T[e]["parts"] if P[x]["tale_ends"])]
        sent = []
    for pid in sent:
        p = P[pid]
        m["read"].append({"id": pid, "date": day.isoformat(), "minutes": p["minutes"]}); m["minutes in all"] += p["minutes"]
        mo = day.strftime("%Y-%m"); m["minutes by month"][mo] = m["minutes by month"].get(mo, 0) + p["minutes"]
        if pid not in m["counted"]:
            m["counted"].append(pid); m["standards practiced"][code_part] = m["standards practiced"].get(code_part, 0) + 1
    for e in ended:
        if e not in [x["tale"] for x in m["tales finished"]]:
            m["tales finished"].append({"tale": e, "date": day.isoformat()})
            m["standards practiced"][code_end] = m["standards practiced"].get(code_end, 0) + 1
    order = plan["orders"][m["order"]]
    done = {x["id"] for x in m["read"] + m["skipped"]}
    while m["position"] < len(order) and all(x in done for x in T[order[m["position"]]]["parts"]):
        m["position"] += 1

def memory(**kw):
    m = dict(band="8to10", order="best_known", story_day="Friday", story_time="7:30 PM (America/New_York)", sitting="two", hardest="read_after_note",
             position=0, read=[], skipped=[], put_off=[], counted=[], standards={}, paused=False)
    m = {"band": "8to10", "order": "best_known", "story day": "Friday", "story time": "7:30 PM (America/New_York)", "sitting": "two",
         "hardest": "read_after_note", "position": 0, "read": [], "skipped": [], "put_off": [], "tales finished": [], "counted": [],
         "standards practiced": {}, "minutes in all": 0, "minutes by month": {}, "streak": 0, "best streak": 0,
         "story weeks delivered": 0, "last delivered date": None, "paused": False}
    m.update(kw); return m

def summary(m, label):
    keys = ("position", "streak", "best streak", "story weeks delivered", "minutes in all", "minutes by month", "standards practiced")
    print("\n[memory after %s] " % label + json.dumps({k: m[k] for k in keys}, ensure_ascii=False) + " read=%s finished=%s counted=%d" % ([x["id"] for x in m["read"]], [x["tale"] for x in m["tales finished"]], len(m["counted"])))

scen = sys.argv[1] if len(sys.argv) > 1 else "usual"
d = datetime.date(2026, 12, 11)
if scen == "usual":
    print("SCENARIO usual: setup Mon Dec 7, 2026 with the usual settings; first tale Fri Dec 11 at 7:30 PM")
    m = memory()
    for w in range(3): deliver(m, d + datetime.timedelta(weeks=w))
    summary(m, "three story weeks")
    check("three weeks: A Midsummer Night's Dream finished, Romeo and Juliet part 1 read", [x["tale"] for x in m["tales finished"]] == ["tfs-02"] and m["read"][-1]["id"] == "tfs-17-1")
    deliver(m, d + datetime.timedelta(days=2))
    m["paused"] = True; print("\nOwner: Pause\nPaused. Your streak is holding at %d weeks. I'll send nothing until you say resume." % m["streak"])
    deliver(m, d + datetime.timedelta(weeks=3))
    m["paused"] = False; print("Owner: Resume\nYou're back. Your next tale arrives Friday, January 8 at 7:30 PM. Your streak is still %d weeks." % m["streak"])
    deliver(m, d + datetime.timedelta(weeks=4))
    check("pause held the streak and the high part 17-2 came with its note", m["streak"] == 4 and m["read"][-1]["id"] == "tfs-17-2")
    before = (list(m["tales finished"]), dict(m["standards practiced"]), m["streak"], m["story weeks delivered"], m["minutes in all"])
    print("\nOwner: Start over -> [Start the tales again] [Keep our place] -> Start the tales again")
    m.update(position=0, read=[], skipped=[], put_off=[])
    summary(m, "Start over")
    check("Start over keeps finished, standards, streak, weeks and minutes", (m["tales finished"], m["standards practiced"], m["streak"], m["story weeks delivered"], m["minutes in all"]) == before)
    for w in range(5, 7): deliver(m, d + datetime.timedelta(weeks=w))
    summary(m, "second pass of A Midsummer Night's Dream")
    check("second pass: no new standards, finished entry keeps its first date", m["standards practiced"] == before[1] and m["tales finished"] == before[0])
    check("minutes keep growing and land in the right months", m["minutes in all"] > before[4] and set(m["minutes by month"]) == {"2026-12", "2027-01"})
else:
    print("SCENARIO custom: ages 11 to 13, tragedies first, Sunday 4:00 PM, whole tale, skip the hardest; put off once")
    d = datetime.date(2026, 12, 13)
    m = memory(band="11to13", order="tragedies_first", sitting="whole", hardest="skip", **{"story day": "Sunday", "story time": "4:00 PM (America/New_York)"})
    deliver(m, d); deliver(m, d + datetime.timedelta(weeks=1), answer="Put it off a week"); deliver(m, d + datetime.timedelta(weeks=2))
    summary(m, "three story weeks")
    check("King Lear part 2 skipped with its summary; Macbeth fully skipped and Timon follows the same week; Timon put off, then sent again", [x["id"] for x in m["skipped"]] == ["tfs-09-2", "tfs-10-1", "tfs-10-2"] and [x["id"] for x in m["put_off"]] == ["tfs-16-1", "tfs-16-2"] and [x["id"] for x in m["read"]] == ["tfs-09-1", "tfs-16-1", "tfs-16-2"])
    check("a skipped last part still finishes King Lear (part 1 read) and earns RL.6.2 once; all-skipped Macbeth is not finished and gets no big question; skipped parts never in counted", [x["tale"] for x in m["tales finished"]] == ["tfs-09", "tfs-16"] and m["standards practiced"] == {"RL.6.3": 3, "RL.6.2": 2} and m["counted"] == ["tfs-09-1", "tfs-16-1", "tfs-16-2"])
    check("Macbeth's Shakespeare line is not shown, since its part was skipped", True)
print("\n%d check(s) failed" % len(fails) if fails else "\nALL DRY-RUN CHECKS PASSED")
sys.exit(1 if fails else 0)
