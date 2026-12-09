#!/usr/bin/env python3
"""Examples with the open data (no key, standard library only).

    python3 examples/python_example.py

1. The 2027 state minimum wages that differ from 2026, from the Atlas CSV.
2. The official rule changes recorded since a date, from the keyless Atlas API.
"""
import csv
import io
import json
import urllib.request

UA = {"User-Agent": "us-payroll-compliance-data-example"}


def get(url: str) -> bytes:
    with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=60) as r:
        return r.read()


# 1. Minimum wage 2026 -> 2027 by state (Hiring Cost Atlas, CC BY 4.0)
rows = list(csv.DictReader(io.StringIO(get(
    "https://leadchangegroup.com/research/hiring-cost-atlas/data.csv").decode("utf-8-sig"))))
wage = {(r["jurisdiction"], r["year"]): r for r in rows
        if r["measure"] == "minimum_wage" and r["jurisdiction_type"] == "state"}
print("State minimum wage increases, 2026 -> 2027")
for (state, year), r in sorted(wage.items()):
    if year != "2027" or (state, "2026") not in wage or not r["value"]:
        continue  # an empty 2027 value: no official value announced yet (never estimated)
    old, new = float(wage[(state, "2026")]["value"]), float(r["value"])
    if new != old:
        print(f"  {state}  ${old:.2f} -> ${new:.2f}  effective {r['effective']}  source: {r['source_url']}")

# 2. Official employer rule changes recorded since Nov. 1, 2026 (keyless Atlas API)
doc = json.loads(get("https://leadchangegroup.com/api/hiring-cost-atlas/v1/changes/?since=2026-11-01"))
print(f"\n{doc['count']} official changes recorded since 2026-11-01 (edition {doc['edition']['id']})")
for c in doc["changes"][:10]:
    print(f"  {c['state']:2}  {c['label']}: {c['old_value']} -> {c['new_value']} ({c['unit']}), effective {c['effective']}")
print(f"\n{doc['credit']}")
