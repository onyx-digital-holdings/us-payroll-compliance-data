#!/usr/bin/env python3
"""Write the current counts and edition into README.md, from data/ and data/MANIFEST.json.

    python3 scripts/update_readme.py            # rewrite the marked numbers
    python3 scripts/update_readme.py --check    # exit 1 if the README is behind the data

Each number sits between <!--n:name--> and <!--/n--> (invisible on GitHub). The script stops if a marker is
missing, so the README can never keep an old count without anyone noticing.
"""
import csv
import datetime
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
README = ROOT / "README.md"


def table(path):
    with open(ROOT / "data" / path, encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


manifest = json.loads((ROOT / "data/MANIFEST.json").read_text())
edition, files = manifest["edition"], manifest["files"]
atlas = table("atlas/data.csv")
calendar = table("payroll-calendar/data.csv")
checked = datetime.date.fromisoformat(edition["checked"])
month = checked.strftime("%B") if checked.month in (5, 6, 7) else checked.strftime("%b") + "."
wage_cities = {r["jurisdiction"] for r in atlas if r["jurisdiction_type"] == "city" and r["measure"] == "minimum_wage"}

numbers = {
    "atlas_rows": files["atlas/data.csv"]["rows"],
    "announced": files["atlas/data-2027-announced.csv"]["rows"],
    "calendar": files["payroll-calendar/data.csv"]["rows"],
    "changes": files["atlas/changes.json"]["rows"],
    "cities": len({r["jurisdiction"] for r in atlas if r["jurisdiction_type"] == "city"}),
    "wage_cities": len(wage_cities),
    "holiday_states": len({r["jurisdiction"] for r in calendar if r["list"] == "state_holiday"}),
    "edition": edition["id"],
    "checked": f"{month} {checked.day}, {checked.year}",
}

old = text = README.read_text()
for name, value in numbers.items():
    text, found = re.subn(rf"(<!--n:{name}-->).*?(<!--/n-->)", rf"\g<1>{value}\g<2>", text)
    if not found:
        sys.exit(f"README.md has no marker for {name}")
text, found = re.subn(r"^# 2027 rules · checked .*$", f"# {edition['stamp']}", text, flags=re.M)
if found != 1:
    sys.exit("README.md: the sample output of /status was not found")

if text == old:
    print("README.md is up to date.")
elif "--check" in sys.argv:
    sys.exit("README.md is behind data/: run python3 scripts/update_readme.py")
else:
    README.write_text(text)
    print("README.md updated.")
