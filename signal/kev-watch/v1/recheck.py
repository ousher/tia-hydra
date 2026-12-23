"""Recompute the KEV-WATCH v1 numbers. Python 3.8+, no dependencies.

  python recheck.py ledger-2026-12-15.jsonl known_exploited_vulnerabilities.json [YYYY-MM-DD]

The second file is CISA's public KEV catalog (JSON). The date is the day the
catalog was fetched; follow-up windows must be closed by the day before it.
"""
import datetime as dt, json, math, sys

ledger, kevfile = sys.argv[1:3]
asof = dt.date.fromisoformat(sys.argv[3]) if len(sys.argv) > 3 else dt.date.today()
day = lambda s: dt.date.fromisoformat(s[:10])
rows = [json.loads(l) for l in open(ledger, encoding="utf-8")]
kev = {v["cveID"]: day(v["dateAdded"]) for v in json.load(open(kevfile, encoding="utf-8"))["vulnerabilities"]}
done = {r["cve"]: r for r in rows if r["type"] in ("resolve", "expire")}
flags = [r for r in rows if r["type"] == "flag"]
test = [r for r in flags if r["cohort"] == "daily" and not r["kev_at_flag"]]
seed = [r for r in flags if r["cohort"] != "daily" and not r["kev_at_flag"]]
NEWS = {"The Hacker News", "BleepingComputer", "SecurityWeek", "Dark Reading"}


def line(name, a, n, b, m):
    if not (a and b):
        return print(f"{name:44} {a}/{n} vs {b}/{m}")
    r = (a / n) / (b / m)
    s = 1.96 * math.sqrt(1 / a - 1 / n + 1 / b - 1 / m)
    print(f"{name:44} {a}/{n} vs {b}/{m}   {r:.1f}x  (95% CI {r * math.exp(-s):.1f}-{r * math.exp(s):.1f})")


def arms(name, S, hit):
    f, c = [r for r in S if r["flagged"]], [r for r in S if not r["flagged"]]
    line(name, sum(map(hit, f)), len(f), sum(map(hit, c)), len(c))


kevhit = lambda r: done.get(r["cve"], {}).get("type") == "resolve"
decided = lambda S, t="9": [r for r in S if r["cve"] in done and done[r["cve"]]["at"][:10] <= t]
print("A. Pre-registered metric (resolved CVEs only)")
arms("daily cohort, 15 Dec (the decision)", decided(test), kevhit)
arms("same, news outlets only", decided([r for r in test if r["source"] in NEWS]), kevhit)
arms("26 Nov, daily cohort only", decided(test, "2026-11-26"), kevhit)
arms("26 Nov, daily + starting cohort pooled", decided(test + seed, "2026-11-26"), kevhit)
print("\nB. Fixed follow-up window, same for both arms (KEV catalog)")
for w in (7, 14, 30, 60):
    M = [r for r in test if day(r["at"]) <= asof - dt.timedelta(days=w + 1)]
    hit = lambda r: r["cve"] in kev and 0 <= (kev[r["cve"]] - day(r["at"])).days <= w
    arms(f"{w} days, all sources", M, hit)
    N = [r for r in M if r["source"] in NEWS]
    arms(f"{w} days, news outlets only", N, hit)
    ev = {}
    for r in N:
        ev.setdefault((r["mention_day"], r["link"], r["flagged"]), []).append(hit(r))
    E = [{"flagged": k[2], "x": any(v)} for k, v in ev.items()]
    arms(f"{w} days, news outlets only, per story", E, lambda e: e["x"])
ctl = [r for r in test if not r["flagged"]]
print("\nC. Context")
print("control CVEs from CISA ICS advisories:", sum("/ics-" in r["link"] for r in ctl), "of", len(ctl))
al = [r for r in flags if r["cohort"] == "daily" and r["flagged"]]
print("flagged daily CVEs already in KEV when recorded (excluded):", sum(bool(r["kev_at_flag"]) for r in al), "of", len(al))
print("recorded one day after the mention:", sum(day(r["at"]) > day(r["mention_day"]) for r in test), "of", len(test))
