# US Payroll Compliance Data: minimum wage by state, payroll tax rates (SUTA, FUTA, FICA) and the 2027 payroll calendar

**Open, sourced US employer data you can load in one line: federal, state and city minimum wages, state unemployment
insurance (SUTA) wage bases and new-employer rates, Social Security, Medicare and FUTA, paid-leave contribution rates,
2027 federal holidays and payroll dates, and every official rule change on record. Each value carries the official
source URL, the publisher and the day it was last checked.**

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.23587547.svg)](https://doi.org/10.5281/zenodo.23587547)
[![Data license: CC BY 4.0](https://img.shields.io/badge/data-CC%20BY%204.0-blue.svg)](https://creativecommons.org/licenses/by/4.0/)
[![Code license: MIT](https://img.shields.io/badge/code-MIT-green.svg)](LICENSE-CODE)
[![Refresh data](https://github.com/onyx-digital-holdings/us-payroll-compliance-data/actions/workflows/refresh.yml/badge.svg)](https://github.com/onyx-digital-holdings/us-payroll-compliance-data/actions/workflows/refresh.yml)
[![Last data commit](https://img.shields.io/github/last-commit/onyx-digital-holdings/us-payroll-compliance-data?label=last%20update)](https://github.com/onyx-digital-holdings/us-payroll-compliance-data/commits/main)
[![OpenAPI 3.1](https://img.shields.io/badge/OpenAPI-3.1-6BA539.svg)](openapi/)
[![Hugging Face](https://img.shields.io/badge/%F0%9F%A4%97%20Hugging%20Face-datasets-yellow.svg)](https://huggingface.co/collections/leadchangegroup/us-payroll-compliance-data-2026-2027-6b19aed8500bb7d89d12503a)

[<img src="https://run.pstmn.io/button.svg" alt="Run in Postman" height="28">](https://app.getpostman.com/run-collection/60806488-e570282d-10f7-4714-8390-bf66e8aead2d?action=collection%2Ffork&source=rip_markdown&collection-url=entityId%3D60806488-e570282d-10f7-4714-8390-bf66e8aead2d%26entityType%3Dcollection%26workspaceId%3Df4a6fdcb-0a97-4caa-90f9-3ec1a062049a)

Published by [LeadChange Group](https://leadchangegroup.com/) from the
[Hiring Cost Atlas](https://leadchangegroup.com/research/hiring-cost-atlas/). This repository mirrors the open files,
snapshots the keyless API every week, and ships OpenAPI 3.1 descriptions and Postman collections for both LeadChange
APIs.

## At a glance

| What | Coverage | Rows* |
|---|---|---|
| Minimum wage | Federal, 50 states + D.C. and <!--n:wage_cities-->11<!--/n--> cities; 2026 rates and the 2027 rates announced or set by law | in `data/atlas/data.csv` |
| SUTA / state unemployment insurance | Taxable wage base, new-employer rate, industry rates where a state sets them, surcharges; 2026-2027 | in `data/atlas/data.csv` |
| Federal payroll taxes | Social Security rate and wage base, Medicare, FUTA rate, credit, wage base and credit reductions | in `data/atlas/data.csv` |
| Paid leave | State PFML / FAMLI / TDI employer rates; paid sick leave accrual and yearly caps by employer size | in `data/atlas/data.csv` |
| Every Atlas value | Federal, 50 states + D.C., <!--n:cities-->12<!--/n--> cities, 2024-2027, one row per jurisdiction, year and measure | <!--n:atlas_rows-->840<!--/n--> |
| 2027 values published so far | Only rows an official source has announced or a statute sets | <!--n:announced-->192<!--/n--> |
| Payroll calendar 2027 | Federal holidays (OPM), Federal Reserve closures, IRS employment tax deadlines, <!--n:holiday_states-->17<!--/n--> states' official holiday lists | <!--n:calendar-->254<!--/n--> |
| Rule changes | Value before and after, effective date, the source's own words | <!--n:changes-->53<!--/n--> |

\* Edition <!--n:edition-->v2027.0.10<!--/n--> (rules checked <!--n:checked-->Dec. 24, 2026<!--/n-->), updated with the data every Monday. Hashes and sources: [`data/MANIFEST.json`](data/MANIFEST.json).
A 2027 value that no official source has published yet is left empty with `status_2027 = not_announced`, never
estimated.

## Quick start

No key, no sign-up (run on Dec. 24, 2026):

```bash
curl -s https://leadchangegroup.com/api/hiring-cost-atlas/v1/payroll-tax-2027/ca/ \
  | jq -c '.rows[] | {item, value_now, value_next, status}' | head -3
```

```text
{"item":"FUTA credit reduction on 2026 wages","value_now":1.5,"value_next":null,"status":"announced"}
{"item":"Unemployment insurance wage base","value_now":7000,"value_next":7000,"status":"announced"}
{"item":"New-employer unemployment rate","value_now":3.4,"value_next":3.4,"status":"announced"}
```

Python, standard library only (the 2027 minimum wages published so far, highest first):

```python
import csv, io, urllib.request

url = "https://leadchangegroup.com/research/hiring-cost-atlas/data.csv"
req = urllib.request.Request(url, headers={"User-Agent": "my-payroll-app/1.0"})  # set any User-Agent
rows = csv.DictReader(io.StringIO(urllib.request.urlopen(req).read().decode("utf-8-sig")))
mw = [r for r in rows if r["measure"] == "minimum_wage" and r["year"] == "2027" and r["value"]]
for r in sorted(mw, key=lambda r: -float(r["value"]))[:3]:
    print(r["jurisdiction"], r["value"], r["effective"], r["publisher"])
```

```text
Seattle 22.14 2027-01-01 Seattle Office of Labor Standards
Denver 19.84 2027-01-01 Denver Labor (Denver Auditor's Office)
San Jose 19 2027-01-01 City of San José, Office of Equality Assurance
```

pandas or 🤗 `datasets` (same table, typed):

```python
from datasets import load_dataset
df = load_dataset("leadchangegroup/us-employer-cost-2026-2027", split="train").to_pandas()
```

Clone and refresh everything:

```bash
git clone https://github.com/onyx-digital-holdings/us-payroll-compliance-data
cd us-payroll-compliance-data
python3 scripts/download.py          # refresh data/ from the live site (no key)
python3 examples/python_example.py   # 2027 minimum wage increases + recent rule changes
```

More requests in [`examples/curl.md`](examples/curl.md).

## What's inside

| Path | What it is |
|---|---|
| [`data/atlas/data.csv`](data/atlas/data.csv) (+ `.json`) | Every Atlas value: federal, 50 states + D.C. and cities, 2024-2027 |
| [`data/atlas/data-2027-announced.csv`](data/atlas/data-2027-announced.csv) | Only the 2027 values an official source has announced or that are set by law |
| [`data/atlas/changes.json`](data/atlas/changes.json) | Official rule changes: value before and after, effective date, the source's own words |
| [`data/atlas/employee-cost-map.csv`](data/atlas/employee-cost-map.csv) | Yearly cost of one employee for a new employer, by state |
| [`data/payroll-calendar/data.csv`](data/payroll-calendar/data.csv) (+ `.json`, `.ics`) | 2027 federal holidays, Federal Reserve closures, IRS deadlines, published state holidays (DOI [10.5281/zenodo.25038736](https://doi.org/10.5281/zenodo.25038736)) |
| [`data/api-snapshots/`](data/api-snapshots/) | The keyless Atlas API's answers (states, 2027 payroll tax tracker, payroll calendar, changes) |
| [`openapi/hiring-cost-atlas-api.openapi.json`](openapi/hiring-cost-atlas-api.openapi.json) | OpenAPI 3.1 of the keyless Atlas API (7 paths). Weekly copy of the [published document](https://leadchangegroup.com/api/hiring-cost-atlas/v1/openapi.json) |
| [`openapi/compliance-data-api.openapi.json`](openapi/compliance-data-api.openapi.json) | OpenAPI 3.1 of the keyed Compliance Data API (10 paths). Weekly copy of the [published document](https://leadchangegroup.com/api/compliance/v1/openapi.json) |
| [`postman/`](postman/) | Postman collections for both APIs (also in the public [Postman workspace](https://www.postman.com/leadchangegroup/leadchange-group-us-payroll-compliance-data-apis/overview)) |
| [`scripts/download.py`](scripts/download.py) | Refreshes every file from leadchangegroup.com (standard library only) |
| [`scripts/update_readme.py`](scripts/update_readme.py) | Writes the current counts and edition into this page |

### Main columns

Atlas files (`data/atlas/data.csv`): `jurisdiction` (state code, city or `US`), `jurisdiction_type` (federal, state,
city), `year`, `measure` (e.g. `minimum_wage`, `sui_wage_base`, `sui_new_employer_rate`, `social_security_wage_base`,
`futa_wage_base`), `value`, `unit` (percent, usd, usd_per_hour, ...), `effective`, `source_url`, `publisher`,
`verified_at`, `state_fips` (text, keeps the leading zero), `status_2027` (announced, set_by_law, not_announced),
`value_2026_in_effect`.

Payroll calendar (`data/payroll-calendar/data.csv`): `list` (federal_holiday, federal_reserve, irs_deadline,
state_holiday), `jurisdiction`, `date`, `weekday`, `name`, `detail`, `source_url`, `publisher`, `verified_at`,
`quote` (the source's own words).

## Two APIs

| | Hiring Cost Atlas API | Compliance Data API v1 |
|---|---|---|
| Base URL | `https://leadchangegroup.com/api/hiring-cost-atlas/v1` | `https://leadchangegroup.com/api/compliance/v1` |
| OpenAPI 3.1 (no key) | [`openapi.json`](https://leadchangegroup.com/api/hiring-cost-atlas/v1/openapi.json) · [`.yaml`](https://leadchangegroup.com/api/hiring-cost-atlas/v1/openapi.yaml) | [`openapi.json`](https://leadchangegroup.com/api/compliance/v1/openapi.json) · [`.yaml`](https://leadchangegroup.com/api/compliance/v1/openapi.yaml) |
| Key | None (CORS open) | Bearer key; `/` and `/status` need none |
| Data | Employer cost by state, 2027 payroll tax tracker, payroll calendar, changes | `minimum-wage` (incl. tipped cash wages, <!--n:wage_cities-->11<!--/n--> cities), `payroll-taxes`, `paid-leave`, `local-employer-costs`, `payroll-calendar`, `changes` |
| Extras | JSON or CSV for changes | `as_of` (values in force on any date), filters, JSON or CSV, ETag/304, signed daily change webhook on Pro |
| Price | Free, CC BY 4.0 | Free test key, 100 requests a day (a sandbox with federal + CA, FL, NY, TX, WA, or every state live; your key email says which); paid plans: [leadchangegroup.com/data/api](https://leadchangegroup.com/data/api/) |

```bash
curl -s https://leadchangegroup.com/api/compliance/v1/status | jq -r '.edition.stamp'
# 2027 rules · checked Dec 24, 2026 · v2027.0.10

export LCG_API_KEY="lcg_test_..."   # your key
curl -s -H "Authorization: Bearer $LCG_API_KEY" \
  "https://leadchangegroup.com/api/compliance/v1/minimum-wage?jurisdiction=CA,IL-chicago&as_of=2027-01-01"
```

To generate a client or import either API into Postman or Insomnia, use the `openapi.json` URLs above: every operation
has a recorded example answer and a curl sample.
[`/.well-known/api-catalog`](https://leadchangegroup.com/.well-known/api-catalog) lists both APIs (RFC 9727).
[`scripts/check_openapi.py`](scripts/check_openapi.py) checks the copies here against those documents and the live API
(every path, its status code and, for the open paths, the body against the schema).

## Sources

Every value comes from the agency that sets it: the Social Security Administration and the IRS for FICA and FUTA,
the U.S. Department of Labor (FUTA credit reductions, tipped wages), each state's labor or workforce agency for
minimum wages and unemployment insurance, state paid-leave programs (e.g. Washington Paid Leave, Colorado FAMLI,
Maryland FAMLI, New York DFS), OPM for federal holidays and the Federal Reserve for bank closures. The row's
`source_url` is the page that states the value and `verified_at` is the day it was last read. Method:
[methodology report](https://doi.org/10.5281/zenodo.23649194) and the
[Atlas page](https://leadchangegroup.com/research/hiring-cost-atlas/).

## Updates

A GitHub Action runs `scripts/download.py` every Monday and commits only when a file changed, with the
counts on this page and the OpenAPI copies. Values change when an
agency publishes a new rate; the busiest weeks are around Jan. 1 and July 1.

## FAQ

**Can I use it commercially?** Yes. The data is CC BY 4.0: use it in products and reports with the credit line below.

**Does it include county minimum wages?** Not in these files (<!--n:wage_cities-->11<!--/n--> cities are). The free
[Jan. 1, 2027 increases list](https://leadchangegroup.com/2027-increases/) covers state, city and county increases.

**How current is it?** The files here are refreshed weekly; the live files and APIs update when an agency changes a
value. `verified_at` on each row tells you when that value was last read at its source.

**Why are some 2027 values empty?** The agency has not published them yet. We never fill a gap with an estimate:
`status_2027` says `not_announced` and `value_2026_in_effect` gives the current value.

**Is this tax or legal advice?** No. It is reference data; confirm a value with the agency before you rely on it.

**I found a wrong value.** Open an issue with the row and the official page, or write to
corrections@leadchangegroup.com.

## Need it in your product or updated automatically?

The data in this dataset stays free under CC BY 4.0 (commercial use included, with credit). If you need the same
sourced values inside your software or kept current for you, LeadChange Group sells them separately:

- **[Data API](https://leadchangegroup.com/data/api/?utm_source=github&utm_medium=dataset&utm_campaign=open-data&utm_content=us-payroll-compliance-data)**: minimum wages (state and city), payroll tax parameters, paid-leave rates, the payroll
  calendar and rule changes, as JSON with `source_url` and `verified_at`. Free sandbox · Builder $49/month ·
  Pro $199/month (adds change webhooks).
- **[2027 State & Local Payroll Tax Rates File](https://leadchangegroup.com/2027-payroll-rates-file/?utm_source=github&utm_medium=dataset&utm_campaign=open-data&utm_content=us-payroll-compliance-data)**: for accounting firms and employers, the state and
  local payroll values that change on Jan. 1, 2027, in Excel and CSV with the source and check date on every row.
  $149 (employer, or a firm with up to 10 clients) or $490 (accounting firm, up to 100), one-time.
- **[Compliance Alerts](https://leadchangegroup.com/employer-law-alerts/?utm_source=github&utm_medium=dataset&utm_campaign=open-data&utm_content=us-payroll-compliance-data)**: an email when a minimum wage or payroll tax rule changes where you have
  staff. Free for one location; $29/month for 3 work locations.
- **Commercial licensing**: [API license and terms](https://leadchangegroup.com/data/api/license/?utm_source=github&utm_medium=dataset&utm_campaign=open-data&utm_content=us-payroll-compliance-data); for production use or redistribution agreements,
  write to hello@leadchangegroup.com.

## Also on

- Hugging Face: [full table](https://huggingface.co/datasets/leadchangegroup/us-employer-cost-2026-2027),
  [minimum wage](https://huggingface.co/datasets/leadchangegroup/us-minimum-wage-by-state-2026-2027),
  [payroll tax rates](https://huggingface.co/datasets/leadchangegroup/us-payroll-tax-rates-suta-futa-fica-2026-2027),
  [payroll calendar](https://huggingface.co/datasets/leadchangegroup/us-federal-holidays-payroll-calendar-2027)
- Kaggle: [US Minimum Wage & Payroll Tax by State 2026-2027](https://www.kaggle.com/datasets/leadchangegroup/us-employer-cost-2026-2027-hiring-cost-atlas),
  [US Federal Holidays & Payroll Calendar 2027](https://www.kaggle.com/datasets/leadchangegroup/us-federal-holidays-payroll-calendar-2027)
- Zenodo (versioned, DOI): <https://doi.org/10.5281/zenodo.23587547> · 2027 payroll calendar with its own DOI:
  <https://doi.org/10.5281/zenodo.25038736> (CSV, JSON and one iCalendar file per state) · versioned GitHub releases:
  [onyx-digital-holdings/us-employer-cost-dataset](https://github.com/onyx-digital-holdings/us-employer-cost-dataset)
- Postman: [public workspace](https://www.postman.com/leadchangegroup/leadchange-group-us-payroll-compliance-data-apis/overview)

## Who each rate applies to

Each row holds one general rate, and its `measure` name does not show every condition. These are the main
ones that change what an employer owes, checked on December 24, 2026:

- **State minimum wage, small employers.** In the [U.S. Department of Labor's table](https://www.dol.gov/agencies/whd/minimum-wage/state) the state rate
  applies to employers with 2 or more employees in Michigan and Vermont, 4 or more in Arkansas, Illinois and
  Nebraska, and 6 or more at one location in West Virginia. Montana and Ohio list a lower rate for some businesses
  under a yearly sales limit.
- **New York and Oregon.** New York's state row ($16.00 in 2026 and 2027) leaves out New York City, Long Island and
  Westchester, where [the rate is $17.00](https://dol.ny.gov/minimum-wage-0). Oregon's is the standard rate: the Portland metro area and the
  non-urban counties have their own.
- **Saint Paul and Chicago.** Saint Paul's 2027 row ($17.02) is for businesses with 101 or more employees; from January 1
  to June 30, 2027 the city sets [$16.37 for 6 to 100 employees and $14.25 for 5 or fewer](https://www.stpaul.gov/news/announcing-city-saint-paul-minimum-wage-rates-2027). Chicago's rate is for
  employers with 4 or more employees.
- **Minnesota Paid Leave.** The 0.22% row (`mn_paid_leave_employer_rate_1_30_employees`) needs two things: 30 or fewer
  employees, and an average wage at or below 150% of the state average
  ([Minn. Stat. § 268B.14](https://www.revisor.mn.gov/statutes/cite/268B.14)). If either fails, the employer's minimum share is 0.44%.
- **State unemployment rates.** A `sui_new_employer_rate` row whose source is the U.S. Department of Labor is the base rate, and
  some states add an assessment on the same wages: [0.55% in South Dakota](https://dlr.sd.gov/ra/businesses/), 0.2% in the District of Columbia and
  0.16% in Maine. Rows with a `sui_surcharge_` measure already list theirs apart.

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

The DOI above is the concept DOI: it always resolves to the latest version. See also [`CITATION.cff`](CITATION.cff)
(GitHub's "Cite this repository" button).

Contact: hello@leadchangegroup.com
