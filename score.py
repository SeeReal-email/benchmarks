#!/usr/bin/env python3
"""Score answers against the frozen labels.

  python score.py 2026-11-30-test2-fresh-domains/results.csv
  python score.py 2026-11-30-test2-fresh-domains/results.csv mine.csv

The second file is optional: a CSV with the columns domain,blocked (1 or 0), for example from another
product you ran yourself. It is then compared with SeeReal on the same domains (exact McNemar test).
Only rows with scored=1 count, the same rule as on the website: a domain is scored only if every
product in that run answered it.
"""
import csv, math, sys
from collections import defaultdict

def mcnemar(b, c):
    n = b + c
    if n == 0:
        return 1.0
    return min(1.0, 2 * sum(math.comb(n, i) for i in range(min(b, c) + 1)) / 2 ** n)

rows = [r for r in csv.DictReader(open(sys.argv[1], encoding="utf-8")) if r.get("scored", "1") == "1"]
other = {}
if len(sys.argv) > 2:
    other = {r["domain"]: r["blocked"] in ("1", "true", "True") for r in csv.DictReader(open(sys.argv[2], encoding="utf-8"))}

groups = defaultdict(list)
for r in rows:
    groups["ALL " + r["label"]].append(r)
    groups[r["group"]].append(r)

print(f"{'group':34} {'n':>4} {'SeeReal blocked':>16}" + (f" {'yours':>8} {'only SR':>8} {'only yours':>10} {'p':>7}" if other else ""))
for g in sorted(groups, key=lambda g: (not g.startswith("ALL"), g)):
    rs = [r for r in groups[g] if not other or r["domain"] in other]
    sr = [r["seereal_action"] == "block" for r in rs]
    line = f"{g:34} {len(rs):>4} {sum(sr):>8} ({100 * sum(sr) / max(1, len(rs)):5.1f}%)"
    if other:
        ot = [other[r["domain"]] for r in rs]
        b = sum(s and not o for s, o in zip(sr, ot)); c = sum(o and not s for s, o in zip(sr, ot))
        line += f" {sum(ot):>8} {b:>8} {c:>10} {mcnemar(b, c):>7.4f}"
    print(line)
print("\nFor legit and relay groups, lower is better: those are real people who would be turned away.")
