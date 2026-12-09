#!/usr/bin/env python3
"""Build openapi/hiring-cost-atlas-api.openapi.json: the keyless Hiring Cost Atlas API (read-only, CC BY 4.0).

Written from the live API's answers (every path is checked by scripts/check_openapi.py). Run:
    python3 scripts/build_atlas_openapi.py
"""
import json
from pathlib import Path

OUT = Path(__file__).resolve().parent.parent / "openapi" / "hiring-cost-atlas-api.openapi.json"
SITE = "https://leadchangegroup.com"

S = lambda t, **k: {"type": t, **k}  # noqa: E731
DAY = {"type": "string", "format": "date"}
NDAY = {"type": ["string", "null"], "format": "date"}
URI = {"type": "string", "format": "uri"}

LICENSE = S("object", properties={"name": S("string"), "url": URI, "attribution": S("string")},
            required=["name", "url", "attribution"])
EDITION = S("object", description="The Atlas edition this answer comes from.", properties={
    "id": S("string", examples=["v2027.0.8"]), "rules_year": S("integer"), "checked": DAY,
    "stamp": S("string"), "began": DAY, "previous": S("string"), "changes": URI})
COLUMN = S("object", properties={"name": S("string"), "description": S("string")})
NOT_FOUND = {"description": "Unknown code or slug.", "content": {"application/json": {"schema": {"$ref": "#/components/schemas/Error"}}}}
BAD = {"description": "A malformed parameter (the reason is in `error`).", "content": {"application/json": {"schema": {"$ref": "#/components/schemas/Error"}}}}

def ok(schema_ref: str, desc: str, csv: bool = False) -> dict:
    content: dict = {"application/json": {"schema": {"$ref": f"#/components/schemas/{schema_ref}"}}}
    if csv:
        content["text/csv"] = {"schema": S("string", description="CSV; the last row is the credit line.")}
    return {"description": desc, "content": content}

spec = {
    "openapi": "3.1.0",
    "info": {
        "title": "LeadChange Hiring Cost Atlas API",
        "version": "v1",
        "summary": "Keyless, read-only US employer cost data: 2027 payroll tax values, the payroll calendar, employer cost by state and official rule changes.",
        "description": (
            "Open data from the LeadChange Group Hiring Cost Atlas, CC BY 4.0. No key, no sign-up; answers are cached "
            "at the edge and allow any origin (CORS). Every value carries its official source URL, the publisher and the "
            "day it was last checked. Credit: \"Data: LeadChange Group\" with a link to "
            "https://leadchangegroup.com/research/hiring-cost-atlas/.\n\n"
            "For filters by date (`as_of`), every dataset with ETags, tipped wages, city minimum wages and signed "
            "webhooks, see the keyed Compliance Data API: https://leadchangegroup.com/data/api/ (free sandbox key)."
        ),
        "termsOfService": f"{SITE}/research/hiring-cost-atlas/",
        "contact": {"name": "LeadChange Group", "url": f"{SITE}/research/hiring-cost-atlas/", "email": "hello@leadchangegroup.com"},
        "license": {"name": "CC BY 4.0", "identifier": "CC-BY-4.0"},
        "x-logo": {"url": f"{SITE}/apple-touch-icon.png"},
    },
    "externalDocs": {"description": "Hiring Cost Atlas: methodology, files and API", "url": f"{SITE}/research/hiring-cost-atlas/"},
    "servers": [{"url": f"{SITE}/api/hiring-cost-atlas/v1"}],
    "security": [],
    "tags": [{"name": "Atlas", "description": "Keyless open data, CC BY 4.0."}],
    "paths": {
        "/states/": {"get": {
            "operationId": "listStates", "tags": ["Atlas"], "summary": "Employer cost by state",
            "description": "The yearly cost of one employee for a new employer in each state and D.C. (a $50,000 salary and $18 an hour), with the overhead share and links to each state's parameters.",
            "responses": {"200": ok("StatesIndex", "The 50 states and D.C., ranked.")}}},
        "/states/{slug}/": {"get": {
            "operationId": "getState", "tags": ["Atlas"], "summary": "One state's cost parameters",
            "description": "Every parameter the Atlas uses for one state (unemployment insurance, paid leave, workers' compensation, health premiums, overtime, cities), for the current and next year, with the federal values and their sources.",
            "parameters": [{"name": "slug", "in": "path", "required": True, "description": "Lowercase state name with hyphens: `california`, `new-york`, `district-of-columbia`.", "schema": S("string", pattern="^[a-z]+(-[a-z]+)*$"), "example": "california"}],
            "responses": {"200": ok("StateDetail", "The state's parameters."), "404": NOT_FOUND}}},
        "/payroll-tax-2027/": {"get": {
            "operationId": "listPayrollTax2027", "tags": ["Atlas"], "summary": "2027 payroll tax tracker",
            "description": "Federal and state payroll values for 2026 and 2027 (Social Security wage base, unemployment insurance wage bases and new-employer rates, employer and employee paid-leave contributions), with each value's status: announced, set by law or pending.",
            "responses": {"200": ok("Tracker", "Every tracked row.")}}},
        "/payroll-tax-2027/{code}/": {"get": {
            "operationId": "getPayrollTax2027", "tags": ["Atlas"], "summary": "2027 payroll tax values for one state",
            "parameters": [{"name": "code", "in": "path", "required": True, "description": "Two-letter postal code, case-insensitive (`ca`), or `us` for the federal values.", "schema": S("string", pattern="^[A-Za-z]{2}$"), "example": "ca"}],
            "responses": {"200": ok("Tracker", "The state's rows."), "404": NOT_FOUND}}},
        "/payroll-calendar-2027/": {"get": {
            "operationId": "listPayrollCalendar2027", "tags": ["Atlas"], "summary": "2027 payroll calendar",
            "description": "Federal holidays (OPM), the days the Federal Reserve Banks close, IRS employment tax deadlines and the state holidays of the states whose official list is published, each with its official source.",
            "responses": {"200": ok("Calendar", "Every calendar row.")}}},
        "/payroll-calendar-2027/{code}/": {"get": {
            "operationId": "getPayrollCalendar2027", "tags": ["Atlas"], "summary": "2027 payroll calendar for one list",
            "parameters": [{"name": "code", "in": "path", "required": True, "description": "`us` for the federal, Federal Reserve and IRS rows, or a state's postal code (`ny`) for its published holiday list (see `states_with_list`).", "schema": S("string", pattern="^[A-Za-z]{2}$"), "example": "us"}],
            "responses": {"200": ok("Calendar", "The list's rows."), "404": NOT_FOUND}}},
        "/changes/": {"get": {
            "operationId": "listChanges", "tags": ["Atlas"], "summary": "Official employer rule changes",
            "description": "Each official change to a state or federal employer payroll value or minimum wage on record: the value before and after, the day it takes effect, the day of the notice (or the first day it was on record), the source's own words and whether a later check still found them. Newest first.",
            "parameters": [
                {"name": "state", "in": "query", "required": False, "description": "One two-letter postal code; `US` for federal values.", "schema": S("string", pattern="^[A-Za-z]{2}$"), "example": "CO"},
                {"name": "since", "in": "query", "required": False, "description": "Only the changes dated on or after this day (YYYY-MM-DD).", "schema": DAY, "example": "2026-11-01"},
                {"name": "format", "in": "query", "required": False, "description": "`json` (default) or `csv`.", "schema": S("string", enum=["json", "csv"], default="json")},
            ],
            "responses": {"200": ok("Changes", "The matching changes.", csv=True), "400": BAD}}},
    },
    "components": {"schemas": {
        "License": LICENSE,
        "Edition": EDITION,
        "Error": S("object", properties={"ok": S("boolean", const=False), "error": S("string")}, required=["error"]),
        "StatesIndex": S("object", properties={
            "license": {"$ref": "#/components/schemas/License"}, "as_of": DAY, "scenario": S("string"),
            "states": S("array", items=S("object", properties={
                "code": S("string"), "state_fips": S("string"), "name": S("string"), "rank": S("integer"),
                "salary_50000": S("object", properties={"total": S("number"), "overhead_pct": S("number")}),
                "hourly_18": S("object", properties={"total": S("number"), "overhead_pct": S("number")}),
                "page": URI, "params": URI})),
            "edition": {"$ref": "#/components/schemas/Edition"}}),
        "StateDetail": S("object", properties={
            "license": {"$ref": "#/components/schemas/License"},
            "params": S("object", description="`states` (this state's parameters: wc, code, name, slug, years, cities, health, overtime), `federal` (by year), `sources`, `federal_min_wage`, `federal_overtime`.", additionalProperties=True),
            "edition": {"$ref": "#/components/schemas/Edition"}}),
        "TrackerRow": S("object", properties={
            "jurisdiction": S("string"), "code": S("string"), "group": S("string", description="ui, leave, employee or federal"),
            "item": S("string"), "unit": S("string"), "value_now": S(["number", "null"]), "value_next": S(["number", "null"]),
            "status": S("string"), "announced_at": NDAY, "effective": NDAY, "source_url": URI, "publisher": S("string"),
            "verified_at": DAY, "source_url_now": {"type": ["string", "null"], "format": "uri"}, "state_fips": S("string"),
            "status_2027": S(["string", "null"])}),
        "Tracker": S("object", properties={
            "license": {"$ref": "#/components/schemas/License"}, "as_of": DAY,
            "years": S("object", properties={"now": S("integer"), "next": S("integer")}),
            "counts": S("object", properties={"announced": S("integer"), "law": S("integer"), "pending": S("integer")}),
            "columns": S("array", items=COLUMN), "rows": S("array", items={"$ref": "#/components/schemas/TrackerRow"}),
            "edition": {"$ref": "#/components/schemas/Edition"}}),
        "CalendarRow": S("object", properties={
            "list": S("string", enum=["federal_holiday", "federal_reserve", "irs_deadline", "state_holiday"]),
            "jurisdiction": S("string"), "date": DAY, "weekday": S("string"), "name": S("string"), "detail": S("string"),
            "source_url": URI, "publisher": S("string"), "verified_at": DAY, "quote": S("string")}),
        "Calendar": S("object", properties={
            "license": {"$ref": "#/components/schemas/License"}, "year": S("integer"), "as_of": DAY,
            "states_with_list": S("array", items=S("string")), "states_pending": S("array", items=S("string")),
            "columns": S("array", items=COLUMN), "rows": S("array", items={"$ref": "#/components/schemas/CalendarRow"}),
            "edition": {"$ref": "#/components/schemas/Edition"}}),
        "Change": S("object", properties={
            "state": S("string"), "parameter": S("string"), "label": S("string"), "unit": S("string"),
            "old_value": S(["number", "null"]), "new_value": S(["number", "null"]),
            "old_derivation": S(["string", "null"]), "new_derivation": S(["string", "null"]),
            "effective": NDAY, "date": DAY, "date_basis": S("string", enum=["announced", "first_seen"]),
            "announced": NDAY, "first_seen": DAY, "detected": S("string", enum=["page_change", "quote_check", "recorded"]),
            "source_read_since": NDAY, "quote": S(["string", "null"]), "source_url": {"type": ["string", "null"], "format": "uri"},
            "publisher": S(["string", "null"]), "verified": S("boolean"),
            "verified_by": {"type": ["string", "null"], "enum": ["quote_check", "manual", None]},
            "verified_on": NDAY, "evidence_hash": S(["string", "null"])}),
        "Changes": S("object", properties={
            "title": S("string"), "about": S("string"), "license": {"$ref": "#/components/schemas/License"},
            "credit": S("string"), "query": S("object", properties={"state": S(["string", "null"]), "since": NDAY}),
            "count": S("integer"), "changes": S("array", items={"$ref": "#/components/schemas/Change"}),
            "edition": {"$ref": "#/components/schemas/Edition"}}),
    }},
}

OUT.write_text(json.dumps(spec, indent=2, ensure_ascii=False) + "\n")
print(f"wrote {OUT.relative_to(OUT.parent.parent)}: {len(spec['paths'])} paths")
