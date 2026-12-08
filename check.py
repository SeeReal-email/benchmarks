#!/usr/bin/env python3
"""Run the domains of a test through the SeeReal API yourself and compare with what we published.

  SEEREAL_API_KEY=sr_... python check.py 2026-11-30-test2-fresh-domains/results.csv > mine.csv

Sends domains only (domain-only mode), one per request, and prints domain,blocked,action,verdict,ms.
Get a free key at https://seereal.email/get-key. 500 domains use 500 checks.
Expect some drift: temp-mail domains die, get listed, or move. That is why every run is dated.
"""
import csv, json, os, sys, time, urllib.request

KEY = os.environ["SEEREAL_API_KEY"]
w = csv.writer(sys.stdout, lineterminator="\n")
w.writerow(["domain", "blocked", "action", "verdict", "ms"])
for r in csv.DictReader(open(sys.argv[1], encoding="utf-8")):
    t = time.perf_counter()
    req = urllib.request.Request("https://app.seereal.email/api/v1/check", data=json.dumps({"domain": r["domain"]}).encode(),
                                 headers={"Authorization": f"Bearer {KEY}", "Content-Type": "application/json"})
    try:
        a = json.loads(urllib.request.urlopen(req, timeout=10).read())
    except Exception as e:
        a = {"action": "error", "verdict": type(e).__name__}
    w.writerow([r["domain"], int(a.get("action") == "block"), a.get("action"), a.get("verdict"),
                round(1000 * (time.perf_counter() - t), 1)])
    time.sleep(0.06)
