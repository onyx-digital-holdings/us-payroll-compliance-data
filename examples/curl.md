# curl examples

## Keyless Hiring Cost Atlas API (CC BY 4.0)

```bash
# Employer cost of one employee in every state (a $50,000 salary and $18 an hour)
curl -s https://leadchangegroup.com/api/hiring-cost-atlas/v1/states/

# Every parameter for one state
curl -s https://leadchangegroup.com/api/hiring-cost-atlas/v1/states/new-york/

# 2027 payroll tax values for California (unemployment insurance, SDI, paid leave)
curl -s https://leadchangegroup.com/api/hiring-cost-atlas/v1/payroll-tax-2027/ca/

# 2027 payroll calendar: federal holidays, Federal Reserve closures, IRS deadlines
curl -s https://leadchangegroup.com/api/hiring-cost-atlas/v1/payroll-calendar-2027/us/

# Official rule changes for Colorado since Oct. 1, 2026, as CSV
curl -s "https://leadchangegroup.com/api/hiring-cost-atlas/v1/changes/?state=CO&since=2026-10-01&format=csv"
```

## Compliance Data API (keyed)

The index and the status endpoint need no key:

```bash
curl -s https://leadchangegroup.com/api/compliance/v1/
curl -s https://leadchangegroup.com/api/compliance/v1/status
```

The datasets need a key (free sandbox key: federal + CA, FL, NY, TX, WA, from https://leadchangegroup.com/data/api/):

```bash
export LCG_API_KEY="lcg_test_..."   # your key

# Minimum wages in force on Jan. 1, 2027 in California and Chicago
curl -s -H "Authorization: Bearer $LCG_API_KEY" \
  "https://leadchangegroup.com/api/compliance/v1/minimum-wage?jurisdiction=CA,IL-chicago&as_of=2027-01-01"

# Daily sync: send the ETag back; nothing changed = 304 with no body
curl -s -i -H "Authorization: Bearer $LCG_API_KEY" -H 'If-None-Match: "<etag from the last answer>"' \
  "https://leadchangegroup.com/api/compliance/v1/payroll-taxes?state=NY"
```
