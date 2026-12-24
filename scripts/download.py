#!/usr/bin/env python3
"""Download the open US payroll compliance data published by LeadChange Group (CC BY 4.0).

Standard library only. Usage:

    python3 scripts/download.py            # refresh every file under data/ and openapi/
    python3 scripts/download.py --check    # download to memory, report what changed, write nothing

Every file comes from https://leadchangegroup.com (the open files and the keyless Hiring Cost Atlas API).
The script writes data/MANIFEST.json with the source URL, SHA-256, size and row count of each file, and the
Atlas edition (id and check date) the API reports.

Credit when you show the data: "Data: LeadChange Group" with a link to the source page.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import io
import json
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

SITE = "https://leadchangegroup.com"
ATLAS_API = f"{SITE}/api/hiring-cost-atlas/v1"
ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
USER_AGENT = "us-payroll-compliance-data/1.0 (+https://github.com/onyx-digital-holdings/us-payroll-compliance-data)"

# (local path under data/, source URL, kind)
FILES: list[tuple[str, str, str]] = [
    # Hiring Cost Atlas: every employer cost parameter by state and year (federal, 50 states, D.C., cities).
    ("atlas/data.csv", f"{SITE}/research/hiring-cost-atlas/data.csv", "csv"),
    ("atlas/data.json", f"{SITE}/research/hiring-cost-atlas/data.json", "json"),
    ("atlas/data-2027-announced.csv", f"{SITE}/research/hiring-cost-atlas/data-2027-announced.csv", "csv"),
    ("atlas/changes.json", f"{SITE}/research/hiring-cost-atlas/changes.json", "json"),
    ("atlas/employee-cost-map.csv", f"{SITE}/research/hiring-cost-atlas/images/employee-cost-map.csv", "csv"),
    # 2027 payroll calendar: federal holidays, Federal Reserve closures, IRS deadlines, state holidays.
    ("payroll-calendar/data.csv", f"{SITE}/research/2027-payroll-calendar/data.csv", "csv"),
    ("payroll-calendar/data.json", f"{SITE}/research/2027-payroll-calendar/data.json", "json"),
    ("payroll-calendar/payroll-calendar.ics", f"{SITE}/research/2027-payroll-calendar/payroll-calendar.ics", "ics"),
    # Snapshots of the keyless Atlas API (same values, API shape).
    ("api-snapshots/states.json", f"{ATLAS_API}/states/", "json"),
    ("api-snapshots/payroll-tax-2027.json", f"{ATLAS_API}/payroll-tax-2027/", "json"),
    ("api-snapshots/payroll-calendar-2027.json", f"{ATLAS_API}/payroll-calendar-2027/", "json"),
    ("api-snapshots/changes.json", f"{ATLAS_API}/changes/", "json"),
    ("api-snapshots/changes.csv", f"{ATLAS_API}/changes/?format=csv", "csv"),
]

# The OpenAPI 3.1 documents each API publishes about itself (no key). openapi/ holds unedited copies.
SPECS: list[tuple[str, str]] = [
    ("hiring-cost-atlas-api.openapi.json", f"{ATLAS_API}/openapi.json"),
    ("compliance-data-api.openapi.json", f"{SITE}/api/compliance/v1/openapi.json"),
]


def fetch(url: str, tries: int = 4) -> bytes:
    for attempt in range(1, tries + 1):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
            with urllib.request.urlopen(req, timeout=60) as r:
                return r.read()
        except (urllib.error.URLError, TimeoutError) as e:
            if attempt == tries:
                raise RuntimeError(f"{url}: {e}") from e
            time.sleep(2 * attempt)
    raise AssertionError("unreachable")


def rows(body: bytes, kind: str) -> int | None:
    if kind == "csv":
        reader = csv.reader(io.StringIO(body.decode("utf-8-sig")))
        data = [r for r in reader if any(c.strip() for c in r)]
        if data and data[-1][0].startswith("Source:"):
            data = data[:-1]  # the credit line some files end with
        return max(len(data) - 1, 0)  # minus the header
    if kind == "json":
        doc = json.loads(body)
        if isinstance(doc, list):
            return len(doc)
        for key in ("rows", "changes", "states", "values", "data"):
            if isinstance(doc.get(key), list):
                return len(doc[key])
        return None
    if kind == "ics":
        return body.count(b"BEGIN:VEVENT")
    return None


def refresh_specs(write: bool) -> int:
    changed = 0
    for name, url in SPECS:
        body = fetch(url)
        doc = json.loads(body)
        if not str(doc.get("openapi", "")).startswith("3.1") or not doc.get("paths"):
            raise RuntimeError(f"{url}: not an OpenAPI 3.1 document")
        dest = ROOT / "openapi" / name
        differs = not dest.exists() or dest.read_bytes() != body
        changed += differs
        if differs and write:
            dest.write_bytes(body)
        print(f"{'changed ' if differs else 'same    '} openapi/{name:34} paths={len(doc['paths'])}")
    return changed


def main() -> int:
    ap = argparse.ArgumentParser(description=(__doc__ or "").splitlines()[0])
    ap.add_argument("--check", action="store_true", help="report changes, write nothing")
    args = ap.parse_args()

    manifest_path = DATA / "MANIFEST.json"
    old = json.loads(manifest_path.read_text()) if manifest_path.exists() else {"files": {}}
    status = json.loads(fetch(f"{SITE}/api/compliance/v1/status"))
    files: dict[str, dict] = {}
    changed: list[str] = []
    for local, url, kind in FILES:
        body = fetch(url)
        if kind == "json":
            json.loads(body)  # refuse to save a body that is not JSON (an error page)
        digest = hashlib.sha256(body).hexdigest()
        files[local] = {"source": url, "sha256": digest, "bytes": len(body), "rows": rows(body, kind)}
        if old["files"].get(local, {}).get("sha256") != digest:
            changed.append(local)
            if not args.check:
                dest = DATA / local
                dest.parent.mkdir(parents=True, exist_ok=True)
                dest.write_bytes(body)
        print(f"{'changed ' if local in changed else 'same    '} {local:42} rows={files[local]['rows']}")

    specs = refresh_specs(write=not args.check)
    if args.check:
        print(f"\n{len(changed) + specs} file(s) would change.")
        return 0
    if not changed and manifest_path.exists():
        print(f"\nNo data file changed; {specs} OpenAPI file(s) updated.")
        return 0
    manifest = {
        "publisher": "LeadChange Group",
        "license": "CC-BY-4.0",
        "attribution": "Data: LeadChange Group (https://leadchangegroup.com/research/hiring-cost-atlas/)",
        "edition": status.get("edition", {}),
        "api_datasets": status.get("datasets", []),
        "downloaded": time.strftime("%Y-%m-%d", time.gmtime()),
        "files": files,
    }
    manifest_path.write_text(json.dumps(manifest, indent=2, ensure_ascii=False) + "\n")
    print(f"\n{len(changed)} file(s) updated; data/MANIFEST.json written.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
