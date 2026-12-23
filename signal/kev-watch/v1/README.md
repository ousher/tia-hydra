# KEV-WATCH v1: a sealed forward test, and its result

**Question.** When the headline of a news item in the daily Cyber Signal cut uses exploitation wording ("exploited", "in the wild", "zero-day" and similar; exact pattern in the pre-registration), does its CVE enter CISA's Known Exploited Vulnerabilities (KEV) catalog more often than CVEs without that wording?

**Verdict on 15 Dec 2026, by the pre-registered rule: PASSED.** 12 of 20 resolved flagged CVEs entered KEV (60 %) vs 6 of 101 in the control arm (5.9 %). Ratio 10.1, pass bar ratio ≥ 5 and flagged rate ≥ 20 %.

**What we think the effect really is: roughly 3–5×, not 10×.** On 22 Dec we re-measured with the same fixed follow-up window for both arms, within news outlets only. This analysis was done after seeing the data and does not change the verdict.

| follow-up window | per CVE | ratio (95 % CI) | per story | ratio (95 % CI) |
|---|---|---|---|---|
| 7 days | 10/23 vs 4/48 | 5.2 (1.8–14.9) | 7/20 vs 4/48 | 4.2 (1.4–12.8) |
| 14 days | 11/23 vs 4/43 | 5.1 (1.8–14.3) | 8/20 vs 4/43 | 4.3 (1.5–12.6) |
| 30 days | 8/17 vs 4/33 | 3.9 (1.4–11.1) | 6/15 vs 4/33 | 3.3 (1.1–10.0) |
| 60 days | 6/10 vs 1/9 | 5.4 (0.8–36.7) | 4/8 vs 1/9 | 4.5 (0.6–32.4) |

## Files

| file | what it is |
|---|---|
| `PREREG-v1.md` | the pre-registration, frozen 26 Sep 2026 before the first ledger entry (in Czech). Rule, thresholds, decision trigger. |
| `ledger-2026-12-15.jsonl` | the ledger up to and including the decision run: 1,995 records, append-only, hash-chained. |
| `decision-v1.json` | the decision record written by the decision run. |
| `report-2026-12-15-rebuilt.json` | the report as of 15 Dec, **rebuilt** from the ledger prefix (see "Known defects"). |
| `anchors/` | two independent timestamps over the ledger head seal in `head.txt`: an OpenTimestamps proof (`root.ots`, Bitcoin blocks 968668 and 968669 for 26 Sep, 980314 for 15 Dec) and an RFC 3161 token from freetsa.org (`root.tsr`, not a qualified TSA): 26 Sep 2026 09:01:52 GMT (seed sealed, record 227) and 15 Dec 2026 18:30:05 GMT (decision run, record 1,995). |
| `recheck.py` | recomputes the verdict, the window table and the figures in points 2, 3, 4 and 6 below. Python, no dependencies. |
| `kev-2026-12-22.json` | the CISA KEV catalog as fetched on 22 Dec 2026 (version 2026.12.22), used by `recheck.py`. |
| `SHA256SUMS` | hashes of everything above. |

## How to check it yourself

1. **The rule was not changed.** The first ledger record (`type: genesis`) carries `prereg_sha256`. It must equal the SHA-256 of `PREREG-v1.md`: `4dd21a4c…7a1f87`.
2. **The ledger was not rewritten.** Each record's `seal` = SHA-256 of `prev` + `\x1e` + the record without `seal`, as JSON with sorted keys, `,` `:` separators, UTF-8. Recompute from genesis:

```python
import hashlib, json
prev = "0" * 64
for n, line in enumerate(open("ledger-2026-12-15.jsonl", encoding="utf-8")):
    r = json.loads(line)
    body = json.dumps({k: v for k, v in r.items() if k != "seal"}, sort_keys=True, separators=(",", ":"), ensure_ascii=False)
    assert r["prev"] == prev and hashlib.sha256((prev + "\x1e" + body).encode()).hexdigest() == r["seal"], n
    prev = r["seal"]
print("ok, head", prev)
```

3. **The ledger existed at that time.** The printed head must equal `anchors/2026-12-15T183001Z/head.txt`, and the seal of record 227 must equal `anchors/2026-09-26T090201Z/head.txt`. `openssl ts -reply -in root.tsr -text` shows that exact digest and the time; verify the signature against freetsa.org's published CA certificate. `ots info root.ots` (OpenTimestamps client) shows the same digest and the Bitcoin block heights; `ots verify -d <digest from head.txt> root.ots` checks it against your own Bitcoin node, or compare the merkle root it prints with that block's header in any block explorer.
4. **The decision used this ledger.** `ledger_sha256` in `decision-v1.json` must equal the SHA-256 of `ledger-2026-12-15.jsonl`.
5. **The numbers.** `python recheck.py ledger-2026-12-15.jsonl kev-2026-12-22.json 2026-12-22`
6. **The KEV side.** Every CVE with `kev_added` can be looked up in CISA's public KEV catalog.

## What argues against the result

1. **The starting cohort failed: 0 of 13.** It was back-filled from late August to September, before the rule was sealed.
2. **The comparison is easy.** 981 of 1,063 control CVEs (92 %) come from CISA industrial (ICS) advisories, which rarely enter KEV. Across all sources the fixed-window ratio is above 50×; that mostly measures the source mix.
3. **The pre-registered metric is badly designed.** It counts resolved CVEs only: a KEV entry resolves at once, a miss after 60 days. Within news outlets alone it gives 12 of 14 vs 5 of 11, a ratio of **1.9**, below our own kill line of 2. Fixed windows avoid this.
4. **The trigger was ambiguous.** The pre-registration says "≥ 20 resolved flagged CVEs" without naming the cohort. We used the daily cohort only and wrote that into the decision script on 13 Dec, when 19 of the 20 results were already visible. Triggered by both cohorts together, the decision would have fallen on 26 Nov: a pass if both cohorts are pooled (8 of 21 vs 3 of 163, ratio 20.7), a kill if judged on the daily cohort alone (8 of 8 vs 3 of 3, ratio 1.0).
5. **Per news event, the pre-registered metric gives 4.5×**, below our own bar. It is a secondary metric and does not decide.
6. **Most flagged CVEs were excluded.** 82 of 111 were already in KEV when we recorded them.
7. **Exploitation wording is not a claim of exploitation.** The pattern also matches headlines about a published exploit or active scanning.

## Known defects in these files (not hidden, not fixed in place)

- `decision-v1.json` says `ratio: 10.17`. The correct value is **10.1** (12/20 ÷ 6/101); 10.17 came from dividing already-rounded rates. Fixed in the script afterwards; the sealed file stays as written.
- `decision-v1.json` contains `floor_flagged` / `floor_control` (41 % vs 0.6 %). That comparison was our own faulty construction: both numbers count undecided CVEs as misses, so the control figure is not an upper bound and the pair proves nothing. Ignore it.
- **Correction, 22 Dec 2026:** an earlier version of this page said our OpenTimestamps proofs never anchored and that nothing reached Bitcoin. That was wrong. Our upgrade tool asked the wrong calendar address for the wrong digest, and we reported its error as a fact. Both proofs are in Bitcoin (blocks 968668, 968669 and 980314, checked against block headers from blockstream.info) and are now included.
- The original 15 Dec report file was **overwritten by a later daily run**, so `report_sha256` in the decision record no longer matches any file. We rebuilt the report from the ledger prefix, whose hash does match `ledger_sha256`.
- **Correction, 23 Dec 2026:** earlier versions of this page gave the within-outlet lift as "about 4.5–5×" without saying that it used a different metric from the verdict, described flagged items as saying that a flaw is exploited, and said two collection days (13 and 15 Dec) were missing. They were not missing: those days brought no new CVE.
- 31 of 1,092 CVEs in the daily test were recorded the day after they appeared, not the same day.

## What this is and is not

It catches fresh exploitation wording in security headlines, usually days before the official list (median lead 4 days, range 0–55). It does not predict which dormant flaws will be weaponised. KEV is a US list: "not in KEV" ≠ "not exploited".

Checked independently by two reviewers on different models, neither seeing the other's notes. One re-ran the full ledger against the live KEV catalog: zero discrepancies.

The metric flaw and the ambiguous trigger were not caught in that check; we found them on 22 Dec.

Next: v2 with a fixed follow-up window, a like-for-like control group, one unambiguous trigger and a fresh ledger. v1 cannot be changed.

TIA · HYDRA · Cyber Signal — https://hydra.tia-framework.com/signal/
