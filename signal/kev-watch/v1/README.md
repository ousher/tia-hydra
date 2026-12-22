# KEV-WATCH v1: a sealed forward test, and its result

**Question.** When a news item in the daily Cyber Signal cut says a flaw is being exploited, does its CVE enter CISA's Known Exploited Vulnerabilities (KEV) catalog more often than the CVEs we saw that day without that signal?

**Verdict on 15 Dec 2026: PASSED.** 12 of 20 resolved flagged CVEs entered KEV (60 %) vs 6 of 101 in the control arm (5.9 %). Ratio 10.1, pass bar ratio ≥ 5 and flagged rate ≥ 20 %.

## Files

| file | what it is |
|---|---|
| `PREREG-v1.md` | the pre-registration, frozen 26 Sep 2026 before the first ledger entry (in Czech). Rule, thresholds, decision trigger. |
| `ledger-2026-12-15.jsonl` | the ledger up to and including the decision run: 1,995 records, append-only, hash-chained. |
| `decision-v1.json` | the decision record written by the decision run. |
| `report-2026-12-15-rebuilt.json` | the report as of 15 Dec, **rebuilt** from the ledger prefix (see "Known defects"). |
| `anchors/` | two independent timestamps over the ledger head seal in `head.txt`: an OpenTimestamps proof (`root.ots`, Bitcoin blocks 968668 and 968669 for 26 Sep, 980314 for 15 Dec) and an RFC 3161 token from freetsa.org (`root.tsr`, not a qualified TSA): 26 Sep 2026 09:01:52 GMT (seed sealed, record 227) and 15 Dec 2026 18:30:05 GMT (decision run, record 1,995). |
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
5. **The KEV side.** Every CVE with `kev_added` can be looked up in CISA's public KEV catalog.

## What argues against the result

1. **The seed cohort failed: 0 of 13.** Back-filled from late August to September; most of those flaws had passed their main 0–7 day window before the rule was sealed.
2. **Per news event, not per CVE, the ratio is 4.5×**, below our own bar. The pre-registration says this secondary metric does not decide; we report it anyway.
3. **Source mix.** 92 % of the control arm are CISA industrial (ICS) advisories, which rarely enter KEV. Within the same outlets the lift is about 4.5–5×.
4. **Two collection days (13 and 15 Dec) are missing** in both arms.

## Known defects in these files (not hidden, not fixed in place)

- `decision-v1.json` says `ratio: 10.17`. The correct value is **10.1** (12/20 ÷ 6/101); 10.17 came from dividing already-rounded rates. Fixed in the script afterwards; the sealed file stays as written.
- `decision-v1.json` contains `floor_flagged` / `floor_control` (41 % vs 0.6 %). That comparison was our own faulty construction: both numbers count undecided CVEs as misses, so the control figure is not an upper bound and the pair proves nothing. Ignore it.
- **Correction, 22 Dec 2026:** an earlier version of this page said our OpenTimestamps proofs never anchored and that nothing reached Bitcoin. That was wrong. Our upgrade tool asked the wrong calendar address for the wrong digest, and we reported its error as a fact. Both proofs are in Bitcoin (blocks 968668, 968669 and 980314, checked against block headers from blockstream.info) and are now included.
- The original 15 Dec report file was **overwritten by a later daily run**, so `report_sha256` in the decision record no longer matches any file. We rebuilt the report from the ledger prefix, whose hash does match `ledger_sha256`.

## What this is and is not

It catches fresh reports of exploitation, typically 1–7 days before the official list (median lead 4 days, range 0–55). It does not predict which dormant flaws will be weaponised. KEV is a US list: "not in KEV" ≠ "not exploited".

Checked independently by two reviewers on different models, neither seeing the other's notes. One re-ran the full ledger against the live KEV catalog: zero discrepancies.

Next: rule v2 with a fresh ledger. v1 cannot be changed.

TIA · HYDRA · Cyber Signal — https://hydra.tia-framework.com/signal/
