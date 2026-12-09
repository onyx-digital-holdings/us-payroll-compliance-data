#!/usr/bin/env python3
"""Build the Postman collections (v2.1) from the two OpenAPI files in openapi/.

    python3 scripts/build_postman.py
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SCHEMA = "https://schema.getpostman.com/json/collection/v2.1.0/collection.json"

QUERY_EXAMPLES = {
    "jurisdiction": "CA,NY,IL-chicago",
    "state": "CO",
    "measure": "",
    "status": "",
    "year": "2027",
    "effective_from": "",
    "effective_to": "",
    "as_of": "2027-01-01",
    "since": "2026-11-01",
    "list": "",
    "format": "json",
}


def params_of(spec, op):
    out = []
    for p in op.get("parameters", []):
        if "$ref" in p:
            p = spec["components"]["parameters"][p["$ref"].split("/")[-1]]
        out.append(p)
    return out


def build(spec_file, out_file, name, description, keyed):
    spec = json.loads((ROOT / "openapi" / spec_file).read_text())
    items = []
    for path, item in spec["paths"].items():
        op = item["get"]
        url_path = path
        query = []
        for p in params_of(spec, op):
            if p["in"] == "path":
                url_path = url_path.replace("{" + p["name"] + "}", str(p.get("example", "")))
            elif p["in"] == "query":
                value = str(p.get("example", QUERY_EXAMPLES.get(p["name"], "")))
                query.append({"key": p["name"], "value": value, "description": p.get("description", ""),
                              "disabled": True})
        segments = [s for s in url_path.split("/") if s]
        raw = "{{baseUrl}}/" + "/".join(segments) + ("/" if url_path.endswith("/") and segments else "")
        request = {
            "method": "GET",
            "header": [{"key": "Accept", "value": "application/json"}],
            "url": {"raw": raw, "host": ["{{baseUrl}}"], "path": segments + ([""] if url_path.endswith("/") and segments else []),
                    "query": query},
            "description": op.get("description", op.get("summary", "")),
        }
        if keyed and op.get("security") == []:
            request["auth"] = {"type": "noauth"}
        items.append({"name": op.get("summary", path), "request": request})
    collection = {
        "info": {"name": name, "description": description, "schema": SCHEMA},
        "item": items,
        "variable": [{"key": "baseUrl", "value": spec["servers"][0]["url"]}],
    }
    if keyed:
        collection["auth"] = {"type": "bearer", "bearer": [{"key": "token", "value": "{{apiKey}}", "type": "string"}]}
        collection["variable"].append({"key": "apiKey", "value": "", "description": "Your key (lcg_test_… sandbox or lcg_live_…). Free sandbox key: https://leadchangegroup.com/data/api/"})
    (ROOT / "postman" / out_file).write_text(json.dumps(collection, indent=2, ensure_ascii=False) + "\n")
    print(f"wrote postman/{out_file}: {len(items)} requests")


build(
    "hiring-cost-atlas-api.openapi.json",
    "hiring-cost-atlas-api.postman_collection.json",
    "LeadChange Hiring Cost Atlas API (keyless, CC BY 4.0)",
    "Keyless, read-only US employer cost data: 2027 payroll tax values, the 2027 payroll calendar, employer cost by "
    "state and official rule changes. Every value has its official source URL and check date. No key needed. "
    "Credit: \"Data: LeadChange Group\". Docs: https://leadchangegroup.com/research/hiring-cost-atlas/",
    keyed=False,
)
build(
    "compliance-data-api.openapi.json",
    "compliance-data-api.postman_collection.json",
    "LeadChange Compliance Data API v1",
    "US minimum wages (federal, 50 states and D.C., 11 cities, tipped wages), state payroll tax parameters, paid-leave "
    "contributions, the payroll calendar and official rule changes, as JSON or CSV with source_url and verified_at on "
    "every row; as_of, filters and ETags. The index and /status need no key; the datasets need a key in "
    "`Authorization: Bearer {{apiKey}}`. Free sandbox key (federal + CA, FL, NY, TX, WA); Builder $49/month; "
    "Pro $199/month. Docs and keys: https://leadchangegroup.com/data/api/",
    keyed=True,
)
