# SeeReal benchmarks: data and scripts

Every number on [seereal.email/benchmark](https://seereal.email/benchmark) comes from the runs in this repo, and so does the A/B test in our post [about mail server homepages](https://seereal.email/en/blog/mail-server-homepage). You get the domains, the labels we froze before calling anything, and SeeReal's own answer for every domain, so you can recount everything yourself or rerun it against the live API.

We don't publish other products' answers per domain, only the anonymised totals that are also on the website ([totals-other-products.json](totals-other-products.json)). Some of their terms don't allow more, and a per-domain list would give away who is who. If you want to compare a product, run it on the same domains yourself and use `score.py`.

## The runs

| Folder | Date | What it tests |
|---|---|---|
| [2026-11-30-test1-public-lists](2026-11-30-test1-public-lists) | 30 Nov 2026 | **Test 1** on the benchmark page. 250 throwaway domains that other people added to two public GitHub lists (disposable-email-domains and FakeFilter) in the weeks before, 230 random websites with a mail server (Tranco rank 1,000 to 200,000), 20 privacy relays. |
| [2026-11-30-test2-fresh-domains](2026-11-30-test2-fresh-domains) | 29 and 30 Nov 2026 | **Test 2**. 220 throwaway domains from our own crawler, 60 of them on no list at all (ours included), plus 260 real domains (businesses, universities, ISP mail, webmail, custom forwarding) and 20 privacy relays. |
| [2026-12-07-origin-check-ab](2026-12-07-origin-check-ab) | 7 Dec 2026 | A/B test of the check that looks at the website behind a domain's mail server. Same engine, check on and off. |
| [2026-12-08-live](2026-12-08-live) | 8 Dec 2026 | **Test 3**. 100 new temp-mail domains on no public list, 183 domains newly added to the two big public lists since 24 Nov, 500 real domains (40 of them on Cloudflare Email Routing) and 20 relays. |

Test 2's throwaway domains come from our own crawler, which favours us on the whole set. The fair rows are the 60 domains on no list and all of Test 1.

## Columns

`results.csv` in the two November folders:

- `domain`, `group`, `label` (`disposable`, `legit` or `relay`). Labels were frozen before the first call and never changed after seeing a result.
- `scored`: 1 if every product in that run answered this domain. Only those rows are counted, for SeeReal too, so all products are scored on the same set. Test 1 has 497 scored rows, Test 2 has 500.
- `seereal_action`: `block`, `review` or `allow`, what the live API returned. `seereal_verdict` is the verdict code, `seereal_is_disposable` is true when SeeReal called it a throwaway domain (as opposed to blocking it because it can't receive mail).
- `seereal_ms`: round trip in milliseconds from one machine in Germany, one request per domain.

`seereal-previous-build-2026-11-29.csv` holds the previous SeeReal build on the same Test 2 domains a day earlier. It is the run we compared against Provider D (two timeouts there, so 58 unlisted domains instead of 60).

## Recount it

```
python score.py 2026-11-30-test2-fresh-domains/results.csv
```

That prints the same numbers as the website: 207 of 220 throwaway domains, 47 of 60 on no list, 0 of 20 relays.

Two real domains in Test 2 were blocked. `30minutesmail.com` is a temp-mail service that ended up in an older control set of real domains. We noticed after freezing and kept the label, so it counts against us. `flashmail.net` had no mail server during the test, so the block was for "can't receive mail", not for being throwaway. That's why the website shows 1 under "real blocked".

## Rerun it

```
SEEREAL_API_KEY=sr_... python check.py 2026-11-30-test2-fresh-domains/results.csv > mine.csv
```

`check.py` sends domains only, no addresses. A free key from [seereal.email/get-key](https://seereal.email/get-key) has 1,000 checks. The results will drift a little: temp-mail domains die, get listed, or move to other mail servers. Every run here is dated for that reason.

To compare another product, put its answers in a CSV with `domain,blocked` and run:

```
python score.py 2026-11-30-test2-fresh-domains/results.csv theirs.csv
```

## Test 3, 8 December

`2026-12-08-live/results.csv` has one row per domain. Labels were frozen before the first call (`dataset.json` SHA-256 `2af7647c…`).

- `seereal_action`, `seereal_verdict`, `seereal_is_disposable`: the live API's answer.
- `seereal_first_contact_verdict`, `seereal_first_contact_is_disposable`: only for `fresh_unlisted`. Our crawler had found these domains, so the live API knows them (100 of 100). To measure a real first contact, a local engine of the same version had every one of them removed from its catalog, crawler feed and learned data. **These first-contact answers are the numbers on the website (94 of 100).**
- About 70 of the 100 are subdomains of a few dynamic-DNS zones, so a handful of operators shape this number.
- `first_contact_recheck_v3858.csv`: the 100 unlisted domains checked again the same way on the faster build (v3.8.5.8). Same verdict for all 100, so again 94 of 100.
- `speed_after_fixes.csv`: the same kind of run later that evening, on 500 other unseen domains, after two more speed fixes (no SMTP catch-all wait while port 25 is blocked, no wait for crt.sh, shorter wait for a lookup that only cached domains can answer in time; 0 verdicts changed in a 220-domain A/B on the server). Domains we know: median 77 ms. Real domains seen for the first time: median 691 ms.
- `speed.csv`: the speed run on 500 domains the API had not seen that day, after a gateway fix on the same evening. The detection run itself waited up to 2.4 s per call for a lookup the fix removed. Domains we know: median 84 ms. Real domains seen for the first time: median 1,164 ms, because the engine waits for its website and mail-server checks.

Not measured this time: Provider B (no credits left), Provider D (daily quota used up) and part of Provider A (its free endpoint stopped answering after about 500 calls). Each product is scored on the domains it answered.

## Origin check A/B

`2026-12-07-origin-check-ab/results.csv` has one row per domain with the verdict with the new check (`verdict_with_check`) and without it (`verdict_without_check`). Both engines ran locally with the same data, minus every test domain. Sets:

- `new_crawler`: 170 domains our crawler first saw on or after 3 Dec, not in the engine's list
- `unknown_ops`: 29 domains from temp-mail sites we did not watch
- `holdout`: 60 catalog domains we hid from the engine
- `real`: 250 real domains

On `unknown_ops`, 8 of 29 were blocked with the check and 3 without. Counting only the 23 that were live (`live` = 1: the domain exists and has a mail server), it's 7 against 2. That's the 2 → 7 in the blog post. On `real`, nothing changed: 0 blocks either way. It's a small sample, so read it as a direction.

## Corrections

Found a mislabelled domain or a number that doesn't add up? Open an issue or write to silas@seereal.email. We fix it and note it here.

## License

Data: CC BY 4.0. Scripts: MIT. Use it however you like, just say where it's from.
