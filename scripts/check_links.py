"""Check every link the plan, skills, README and SOURCES use. Run from the repo root: python3 scripts/check_links.py
- Store links (x.ai/bot/...) must load and the page title must name the bot the plan expects.
- raw.githubusercontent.com links to this repo must load; until the repo is pushed, a link whose file exists locally
  counts as waiting for the push (PEND), not failed. A folder link is checked through the GitHub contents API.
- Every other link must answer 200 (one retry after 20 seconds for a 5xx or timeout).
Writes data/link-report.json and exits 1 if any link failed."""
import json, re, sys, time, pathlib, urllib.request, urllib.error, datetime, html
ROOT = pathlib.Path(__file__).resolve().parent.parent
REPO = ROOT.name if ROOT.name != "repo" else ROOT.parent.name
UA = {"User-Agent": "Mozilla/5.0 (Omega Home Library link check)"}


def sources():
    files = list((ROOT / "plans").glob("*.json")) + list((ROOT / "curation").glob("*")) + [ROOT / "README.md", ROOT / "SOURCES.md"]
    for sk in (ROOT / "skills", ROOT.parent / "skills"):
        files += list(sk.rglob("*.md"))
    return [p for p in files if p.exists() and p.is_file()]


def urls():
    found = set()
    for p in sources():
        found |= set(re.findall(r"https?://[^\s\"'<>)\]`]+", p.read_text(encoding="utf-8")))
    return sorted(u.rstrip(".,;:") for u in found)


def expected_names():
    names = {}
    for p in (ROOT / "plans").glob("*.json"):
        d = json.loads(p.read_text(encoding="utf-8"))
        for ns in (d.get("meta") or {}).get("next_shelf") or []:
            if ns.get("link"):
                names[ns["link"]] = ns["name"]
    return names


def fetch(u):
    req = urllib.request.Request(u, headers=UA)
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            return r.status, r.read(600000)
    except urllib.error.HTTPError as e:
        return e.code, b""
    except Exception as e:
        return str(e)[:80], b""


def local(u):
    m = re.match(r"https://raw\.githubusercontent\.com/Play-Omega-Games/%s/main/(.*)$" % re.escape(REPO), u)
    if not m:
        return None
    p = ROOT / m.group(1)
    return str(p.relative_to(ROOT)) if (p.is_dir() if m.group(1).endswith("/") else p.is_file()) else None


if __name__ == "__main__":
    names, rep = expected_names(), []
    for u in urls():
        st, body = fetch(u)
        if st != 200 and (not isinstance(st, int) or st >= 500):
            time.sleep(20); st, body = fetch(u)
        rec = {"url": u, "status": st}
        lf = local(u)
        if st != 200 and lf:
            rec.update(ok=True, pending_push=True, local=lf); tag = "PEND"
        else:
            ok = st == 200
            if ok and u in names:
                t = re.search(rb"<title>(.*?)</title>", body, re.S)
                rec["title"] = html.unescape(t.group(1).decode("utf-8", "replace")).strip() if t else ""
                ok = names[u].lower() in rec["title"].lower()
            rec.update(ok=ok, pending_push=False); tag = "OK  " if ok else "FAIL"
        rep.append(rec)
        print(tag, st, u, ("-> " + rec["local"]) if rec.get("local") else "", rec.get("title", ""))
    (ROOT / "data").mkdir(exist_ok=True)
    (ROOT / "data" / "link-report.json").write_text(json.dumps({"checked": datetime.datetime.now().isoformat(timespec="minutes"), "results": rep}, indent=1, ensure_ascii=False) + "\n")
    bad = [r for r in rep if not r["ok"]]
    print("%d links: %d live, %d waiting for the repo push (file present locally), %d failed" % (
        len(rep), sum(r["ok"] and not r["pending_push"] for r in rep), sum(r["pending_push"] for r in rep), len(bad)))
    sys.exit(1 if bad else 0)
