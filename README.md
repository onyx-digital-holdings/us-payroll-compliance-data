# US Payroll Compliance Data 2027

**Open, sourced US employer payroll data: state and federal minimum wages, state unemployment insurance (SUTA) wage
bases and new-employer rates, FICA and FUTA, paid-leave contribution rates, the 2027 payroll calendar and every
official rule change on record. Each value carries the official source URL, the publisher and the day it was last
checked.**

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.23587547.svg)](https://doi.org/10.5281/zenodo.23587547)
[![Data license: CC BY 4.0](https://img.shields.io/badge/data-CC%20BY%204.0-blue.svg)](https://creativecommons.org/licenses/by/4.0/)
[![Code license: MIT](https://img.shields.io/badge/code-MIT-green.svg)](LICENSE-CODE)

Published by [LeadChange Group](https://leadchangegroup.com/) from the
[Hiring Cost Atlas](https://leadchangegroup.com/research/hiring-cost-atlas/). This repository mirrors the open files,
snapshots the keyless API, and ships OpenAPI 3.1 descriptions and Postman collections for both LeadChange APIs.
The edition and the download date of the files here are in [`data/MANIFEST.json`](data/MANIFEST.json).

## What's inside

| Path | What it is | Rows* |
|---|---|---|
| [`data/atlas/data.csv`](data/atlas/data.csv) (+ `.json`) | Every Atlas value: federal, 50 states + D.C. and cities, 2024-2027, one row per jurisdiction, year and measure | 831 |
| [`data/atlas/data-2027-announced.csv`](data/atlas/data-2027-announced.csv) | Only the 2027 values an official source has announced or that are set by law | 111 |
| [`data/atlas/changes.json`](data/atlas/changes.json) | Official rule changes: value before and after, effective date, the source's own words | 47 |
| [`data/atlas/employee-cost-map.csv`](data/atlas/employee-cost-map.csv) | Yearly cost of one employee for a new employer, by state | 51 |
| [`data/payroll-calendar/data.csv`](data/payroll-calendar/data.csv) (+ `.json`, `.ics`) | 2027 federal holidays, Federal Reserve closures, IRS employment tax deadlines, published state holidays | 254 |
| [`data/api-snapshots/`](data/api-snapshots/) | The keyless Atlas API's answers (states, 2027 payroll tax tracker, payroll calendar, changes) | — |
| [`openapi/hiring-cost-atlas-api.openapi.json`](openapi/hiring-cost-atlas-api.openapi.json) | OpenAPI 3.1 of the keyless Atlas API | 7 paths |
| [`openapi/compliance-data-api.openapi.json`](openapi/compliance-data-api.openapi.json) | OpenAPI 3.1 of the keyed Compliance Data API | 10 paths |
| [`postman/`](postman/) | Postman collections for both APIs (also in the public [Postman workspace](https://www.postman.com/leadchangegroup/leadchange-group-us-payroll-compliance-data-apis/overview)) | — |
| [`scripts/download.py`](scripts/download.py) | Refreshes every file from leadchangegroup.com (standard library only) | — |

\* As of the Dec. 8, 2026 edition (`v2027.0.8`). Current counts: `data/MANIFEST.json`.

Main columns of the Atlas files: `jurisdiction`, `jurisdiction_type` (federal, state, city), `year`, `measure`
(e.g. `minimum_wage`, `sui_wage_base`, `sui_new_employer_rate`, `social_security_wage_base`, `futa_wage_base`),
`value`, `unit`, `effective`, `source_url`, `publisher`, `verified_at`, `status_2027` (announced, set_by_law,
not_announced). A 2027 value no official source has published yet is left empty, never estimated.

## Sources

Every value comes from the agency that sets it: the Social Security Administration and the IRS for FICA and FUTA,
the U.S. Department of Labor (FUTA credit reductions, tipped wages), each state's labor or workforce agency for
minimum wages and unemployment insurance, state paid-leave programs (e.g. Washington Paid Leave, Colorado FAMLI,
Maryland FAMLI, New York DFS), OPM for federal holidays and the Federal Reserve for bank closures. The row's
`source_url` is the page that states the value and `verified_at` is the day it was last read. Method:
[methodology report](https://doi.org/10.5281/zenodo.23649195) and the
[Atlas page](https://leadchangegroup.com/research/hiring-cost-atlas/).

## Quick start

```bash
git clone https://github.com/onyx-digital-holdings/us-payroll-compliance-data
cd us-payroll-compliance-data
python3 scripts/download.py          # refresh data/ from the live site (no key)
python3 examples/python_example.py   # 2027 minimum wage increases + recent rule changes
```

```python
import csv, io, urllib.request
url = "https://leadchangegroup.com/research/hiring-cost-atlas/data.csv"
rows = csv.DictReader(io.StringIO(urllib.request.urlopen(url).read().decode("utf-8-sig")))
ca_2027 = [r for r in rows if r["jurisdiction"] == "CA" and r["year"] == "2027"]
```

More in [`examples/curl.md`](examples/curl.md).

## Two APIs

**Keyless Hiring Cost Atlas API** (free, CC BY 4.0, CORS open): base
`https://leadchangegroup.com/api/hiring-cost-atlas/v1`.

```bash
curl -s https://leadchangegroup.com/api/hiring-cost-atlas/v1/payroll-tax-2027/ca/
curl -s "https://leadchangegroup.com/api/hiring-cost-atlas/v1/changes/?since=2026-11-01&format=csv"
```

**Compliance Data API** (keyed): base `https://leadchangegroup.com/api/compliance/v1`. Six datasets
(`minimum-wage`, `payroll-taxes`, `paid-leave`, `local-employer-costs`, `payroll-calendar`, `changes`) as JSON or
CSV, with `as_of` (the values in force on a day), filters, ETags, tipped wages and 11 city minimum wages; signed daily
webhooks on Pro. Same CC BY 4.0 data. Plans: free sandbox key (federal + CA, FL, NY, TX, WA), Builder $49/month,
Pro $199/month. Docs and keys: <https://leadchangegroup.com/data/api/>.

```bash
curl -s https://leadchangegroup.com/api/compliance/v1/status       # no key needed
curl -s -H "Authorization: Bearer $LCG_API_KEY" \
  "https://leadchangegroup.com/api/compliance/v1/minimum-wage?jurisdiction=CA,IL-chicago&as_of=2027-01-01"
```

Postman: [public workspace](https://www.postman.com/leadchangegroup/leadchange-group-us-payroll-compliance-data-apis/overview) with both collections (set `apiKey` for the keyed one).

Both OpenAPI files are checked against the live API by [`scripts/check_openapi.py`](scripts/check_openapi.py)
(every path, its status code and, for the open paths, the body against the schema).

## Updates

A GitHub Action runs `scripts/download.py` every Monday and commits only when a file changed. Values change when an
agency publishes a new rate; the busiest weeks are around Jan. 1 and July 1. To report a wrong value:
corrections@leadchangegroup.com (with the official source).

## What this data is not

- Not legal or tax advice: confirm a value with the agency before you rely on it.
- It does not calculate withholding or paychecks.
- City coverage is limited to the cities listed in the files, not every county and city in the US.

## License and credit

- Data (everything under `data/`, the OpenAPI descriptions and the Postman collections):
  [CC BY 4.0](LICENSE). Credit: **"Data: LeadChange Group"** with a link to
  <https://leadchangegroup.com/research/hiring-cost-atlas/>.
- Code (`scripts/`, `examples/`, `.github/`): [MIT](LICENSE-CODE).

## Cite

> LeadChange Research Team, LeadChange Group (2026). *Hiring Cost Atlas: US Employer Cost Dataset 2026-2027*.
> Zenodo. https://doi.org/10.5281/zenodo.23587547

The DOI above is the concept DOI: it always resolves to the latest version. See also [`CITATION.cff`](CITATION.cff).

## Related

- Versioned dataset releases: [onyx-digital-holdings/us-employer-cost-dataset](https://github.com/onyx-digital-holdings/us-employer-cost-dataset)
- Kaggle: [US Employer Cost 2026-2027 (Hiring Cost Atlas)](https://www.kaggle.com/datasets/leadchangegroup/us-employer-cost-2026-2027-hiring-cost-atlas)
- Jan. 1, 2027 minimum wage increases by state, city and county: <https://leadchangegroup.com/2027-increases/>

Contact: hello@leadchangegroup.com
