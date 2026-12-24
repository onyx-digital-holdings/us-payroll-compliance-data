#!/usr/bin/env python3
"""Check both OpenAPI files against the live API: the copy is the one the API publishes, every path answers with its
status code and (where open) its JSON shape.

    pip install openapi-spec-validator jsonschema   # optional: also validates the specs and the bodies
    python3 scripts/check_openapi.py
"""
import json
import sys
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
UA = {"User-Agent": "us-payroll-compliance-data/check"}
try:
    from openapi_spec_validator import validate as validate_spec
    import jsonschema
except ImportError:  # the status checks still run
    validate_spec = jsonschema = None


def get(url):
    try:
        with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=60) as r:
            return r.status, r.headers.get("Content-Type", ""), r.read()
    except urllib.error.HTTPError as e:
        return e.code, e.headers.get("Content-Type", ""), e.read()


def resolve(spec, schema):
    """Inline $refs so jsonschema can check a body without a registry."""
    if isinstance(schema, dict):
        if "$ref" in schema:
            name = schema["$ref"].split("/")[-1]
            return resolve(spec, spec["components"]["schemas"][name])
        return {k: resolve(spec, v) for k, v in schema.items()}
    if isinstance(schema, list):
        return [resolve(spec, v) for v in schema]
    return schema


failures = 0


def check(label, ok):
    global failures
    print(("ok   " if ok else "FAIL ") + label)
    failures += 0 if ok else 1


# 0. The files here are the documents the APIs publish today.
for name, api in (("hiring-cost-atlas-api", "hiring-cost-atlas"), ("compliance-data-api", "compliance")):
    status, _, body = get(f"https://leadchangegroup.com/api/{api}/v1/openapi.json")
    check(f"openapi/{name}.openapi.json is the published document",
          status == 200 and body == (ROOT / f"openapi/{name}.openapi.json").read_bytes())

# 1. The keyless Atlas API: every path answers 200 JSON matching its schema; unknown codes answer 404.
atlas = json.loads((ROOT / "openapi/hiring-cost-atlas-api.openapi.json").read_text())
base = atlas["servers"][0]["url"]
if validate_spec:
    validate_spec(atlas)
    check("hiring-cost-atlas-api.openapi.json is valid OpenAPI 3.1", True)
for path, item in atlas["paths"].items():
    op = item["get"]
    url = base + path
    for p in op.get("parameters", []):
        if p["in"] == "path":
            url = url.replace("{" + p["name"] + "}", str(p["example"]))
    status, ctype, body = get(url)
    good = status == 200 and ctype.startswith("application/json")
    if good and jsonschema:
        schema = resolve(atlas, op["responses"]["200"]["content"]["application/json"]["schema"])
        jsonschema.validate(json.loads(body), schema)
    check(f"GET {url} -> {status}", good)
    if "404" in op["responses"] and "{" in path:
        bad = base + path.replace("{slug}", "narnia").replace("{code}", "zz")
        check(f"GET {bad} -> 404", get(bad)[0] == 404)
for q, want in (("?state=CO&since=2026-10-01", 200), ("?format=csv", 200), ("?state=XX", 400), ("?since=yesterday", 400)):
    status, ctype, _ = get(f"{base}/changes/{q}")
    check(f"GET /changes/{q} -> {status}", status == want)

# 2. The keyed Compliance Data API: open paths answer 200; keyed paths refuse a request with no key (401, Error body).
comp = json.loads((ROOT / "openapi/compliance-data-api.openapi.json").read_text())
base = comp["servers"][0]["url"]
if validate_spec:
    validate_spec(comp)
    check("compliance-data-api.openapi.json is valid OpenAPI 3.1", True)
for path, item in comp["paths"].items():
    op = item["get"]
    status, ctype, body = get(base + path)
    want = 200 if op.get("security") == [] else 401
    good = status == want and ctype.startswith("application/json")
    if good and want == 401:
        good = json.loads(body).get("error", {}).get("status") == 401
    if good and want == 200 and jsonschema:
        schema = resolve(comp, op["responses"]["200"]["content"]["application/json"]["schema"])
        jsonschema.validate(json.loads(body), schema)
    check(f"GET {base + path} -> {status} (expected {want})", good)

print(f"\n{failures} failure(s)")
sys.exit(1 if failures else 0)
