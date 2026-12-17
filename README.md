# ATS Job Search examples

Runnable examples for [**hiringdata-io/ats-job-search**](https://apify.com/hiringdata-io/ats-job-search), an Apify Actor that searches open jobs published on company career sites running **Greenhouse, Lever, Ashby, Workable, Recruitee and Personio**.

One search covers all six applicant tracking systems. Filter by keyword, location, remote, posted date, salary, department, seniority and ATS, and get one normalized row per job with a direct link to the employer's own posting.

- Pricing: **$0.004 per job row returned** ($4 per 1,000 jobs). No job charge when nothing matches.
- `maxResults` caps both the number of rows and the cost. The examples below default to 5 rows (at most $0.02).

## Contents

| Path | What it is |
| --- | --- |
| [`python/search_jobs.py`](python/search_jobs.py) | Python example using `apify-client` |
| [`node/search_jobs.mjs`](node/search_jobs.mjs) | Node.js example using built-in `fetch` (Node 18+) |
| [`python/export_csv.py`](python/export_csv.py) | Export results to CSV (from a saved JSON file or a new search) |
| [`docs/tutorial.md`](docs/tutorial.md) | Full tutorial: search jobs across Greenhouse, Lever and Ashby career sites with one API |
| [`docs/mcp.md`](docs/mcp.md) | Use the Actor as a tool from an AI agent via the Apify MCP server |
| [`examples/`](examples/) | Real output from the runs shown below (JSON and CSV) |

## Setup

1. Create an [Apify account](https://console.apify.com/sign-up) and copy your API token from **Settings → API & Integrations**.
2. Put the token in an environment variable. Never commit it.

```bash
export APIFY_TOKEN=your_token_here
```

Python:

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
```

Node.js: no install needed (uses built-in `fetch`, Node 18 or newer).

## Python

```bash
python python/search_jobs.py --keywords "data engineer" --remote --max-results 5
```

Options: `--keywords`, `--locations`, `--remote`, `--posted-within-days`, `--max-results`, `--out`.

### Real output (run on 2026-12-17)

```text
Run status: SUCCEEDED
Input: {"keywords": ["data engineer"], "locations": [], "remoteOnly": true, "maxResults": 5}
Rows returned: 5
- Senior Data Engineer @ Motive | United States - Remote | United States | remote | 150000-200000 USD/year | greenhouse | https://job-boards.greenhouse.io/gomotive/jobs/8980059002
- Senior Data Engineer (w/m/d) - deutschlandweit remote oder hybrid in Berlin @ Arsipa GmbH | Berlin | remote | recruitee | https://arsipa.recruitee.com/o/senior-data-engineer-wmd-deutschlandweit-remote-oder-hybrid-in-berlin
- Denodo Data Engineer @ NTT DATA, Europe & LATAM, Branch in USA, Inc. | LATAM | LATAM (Remote) | remote | greenhouse | https://job-boards.greenhouse.io/nttdatausa/jobs/8985587002
- Data Engineer, People Innovation Labs @ OpenAI | San Francisco | US - Remote | 266000-385000 USD/year | ashby | https://jobs.ashbyhq.com/openai/6fd4c9f4-2599-4017-aed6-de901c9b1a62
- Data Engineer @ Blueprint Technologies | Washington, DC Metro Area (DMV) | Remote | remote | greenhouse | https://job-boards.greenhouse.io/bpcs/jobs/8484198
Saved full rows to examples/python_output.json
```

The run reported 446,210 jobs in the index and 393 matches; the 5 newest were returned and 5 job rows were charged.

| Title | Company | Location | ATS | Salary | Job |
| --- | --- | --- | --- | --- | --- |
| Senior Data Engineer | Motive | United States - Remote | United States | greenhouse | 150,000–200,000 USD | [link](https://job-boards.greenhouse.io/gomotive/jobs/8980059002) |
| Senior Data Engineer (w/m/d) - deutschlandweit remote oder hybrid in Berlin | Arsipa GmbH | Berlin | recruitee | not disclosed | [link](https://arsipa.recruitee.com/o/senior-data-engineer-wmd-deutschlandweit-remote-oder-hybrid-in-berlin) |
| Denodo Data Engineer | NTT DATA, Europe & LATAM, Branch in USA, Inc. | LATAM | LATAM (Remote) | greenhouse | not disclosed | [link](https://job-boards.greenhouse.io/nttdatausa/jobs/8985587002) |
| Data Engineer, People Innovation Labs | OpenAI | San Francisco | US - Remote | ashby | 266,000–385,000 USD | [link](https://jobs.ashbyhq.com/openai/6fd4c9f4-2599-4017-aed6-de901c9b1a62) |
| Data Engineer | Blueprint Technologies | Washington, DC Metro Area (DMV) | Remote | greenhouse | not disclosed | [link](https://job-boards.greenhouse.io/bpcs/jobs/8484198) |

One full row from the same run (description snippet shortened):

```json
{
  "title": "Senior Data Engineer",
  "company": "Motive",
  "companySlug": "gomotive",
  "ats": "greenhouse",
  "jobUrl": "https://job-boards.greenhouse.io/gomotive/jobs/8980059002",
  "applyUrl": "https://job-boards.greenhouse.io/gomotive/jobs/8980059002",
  "location": "United States - Remote | United States",
  "locations": [
    "United States - Remote",
    "United States"
  ],
  "country": null,
  "isRemote": true,
  "workplaceType": "remote",
  "employmentType": null,
  "department": "Data",
  "team": null,
  "seniority": "senior",
  "salaryMin": 150000,
  "salaryMax": 200000,
  "salaryCurrency": "USD",
  "salaryPeriod": "year",
  "salaryAnnualMin": 150000,
  "salaryAnnualMax": 200000,
  "salarySource": "description",
  "postedAt": "2026-12-15T21:15:24+00:00",
  "updatedAt": "2026-12-15T21:15:47+00:00",
  "descriptionSnippet": "Who we are: Motive empowers the people who run physical operations with tools to make their work safer, more p…",
  "jobId": "8980059002",
  "boardUrl": "https://job-boards.greenhouse.io/gomotive",
  "indexedAt": "2026-12-15T21:35:11+00:00"
}
```

<!-- Screenshot placeholder: add docs/images/console-output.png showing the dataset table in Apify Console, if you want a visual. -->

## Node.js

```bash
node node/search_jobs.mjs --keywords "product designer" --remote --posted-within-days 30 --max-results 5
```

Real output (run on 2026-12-17):

```text
Input: {"keywords":["product designer"],"locations":[],"remoteOnly":true,"maxResults":5,"postedWithinDays":30}
Rows returned: 5
- Product Designer (UI/UX) @ BJAK | Ireland | remote | ashby | https://jobs.ashbyhq.com/bjakcareer/aaf21dcf-7ee5-4033-8cc8-e502dd58407c
- Product Designer (UI/UX) @ BJAK | Vietnam | remote | ashby | https://jobs.ashbyhq.com/bjakcareer/bfbce6c4-1882-4c9b-bb8e-2475da437648
- Product Designer (UI/UX) @ BJAK | Austria | remote | ashby | https://jobs.ashbyhq.com/bjakcareer/0ec5f94d-e4cf-4e54-acbd-30f8aa1dc2e2
- Product Designer (UI/UX) @ BJAK | China | remote | ashby | https://jobs.ashbyhq.com/bjakcareer/0506fe0e-54e8-4efe-b236-5823e82696f3
- Product Designer (UI/UX) @ BJAK | United States | remote | ashby | https://jobs.ashbyhq.com/bjakcareer/3dfde650-4e74-4668-b190-6c832dd10797
Saved full rows to examples/node_output.json
```

## curl

```bash
curl -X POST "https://api.apify.com/v2/acts/hiringdata-io~ats-job-search/run-sync-get-dataset-items" \
  -H "Authorization: Bearer $APIFY_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"keywords":["machine learning engineer"],"locations":["US"],"postedWithinDays":7,"maxResults":20}'
```

## CSV export

Convert a saved JSON result (no cost):

```bash
python python/export_csv.py --from-json examples/python_output.json --out examples/jobs.csv
```

Or run a new search and write CSV directly:

```bash
python python/export_csv.py --keywords "data engineer" --remote --max-results 5 --out jobs.csv
```

## AI agents (MCP)

Add `https://mcp.apify.com/?tools=hiringdata-io/ats-job-search` to your MCP client. See [`docs/mcp.md`](docs/mcp.md).

## Input reference

All fields are optional. Filters combine with AND; values inside one list combine with OR. See the Actor's input tab for the authoritative schema.

| Field | Type | Description |
| --- | --- | --- |
| `keywords` | string[] | Title keywords or phrases, whole-word match on title, department and team |
| `excludeKeywords` | string[] | Drop titles containing any of these |
| `searchInDescription` | boolean | Also match keywords in the first ~400 characters of the description |
| `locations` | string[] | Location text; `US`, `UK`, `EU` expand to common country and city names |
| `remoteOnly` | boolean | Only jobs marked remote or with "Remote" in a location |
| `postedWithinDays` | integer | Only jobs first published in the last N days |
| `minSalary` | integer | Only jobs with a disclosed annualized salary max at least this |
| `salaryCurrency` | string | Currency for `minSalary`, e.g. `USD` |
| `departments` | string[] | Department or team text |
| `seniority` | string[] | `intern`, `entry`, `mid`, `senior`, `manager`, `director`, `executive` |
| `employmentTypes` | string[] | Text in the employment type, e.g. `full`, `contract` |
| `atsPlatforms` | string[] | `greenhouse`, `lever`, `ashby`, `workable`, `recruitee`, `personio` |
| `companies` | string[] | Live search of up to 200 specific companies (names, board URLs or `ats:slug`) |
| `maxResults` | integer | Max rows returned, newest first (default 20) |
| `includeDescriptionSnippet` | boolean | Include the description snippet (default true) |

## Limits

- Not covered: Workday, iCIMS, SmartRecruiters, Taleo and custom in-house career sites.
- The index was fully built on 2026-12-14 and is refreshed in 7 rolling shards, one shard per day, so a given board can be up to about a week old. Each row has `indexedAt`. Use `companies` for live results on specific companies.
- Salary is present only when the employer publishes it.
- Keywords match title, department and team (plus the description snippet with `searchInDescription`), not the full description.

## License

[MIT](LICENSE)
