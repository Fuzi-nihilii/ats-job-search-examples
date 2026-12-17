# How to search jobs across Greenhouse, Lever and Ashby career sites with one API

If you have ever tried to collect job postings for a project, you have probably noticed that a large share of tech and startup jobs never live on a single website. Each company runs its own careers page, usually powered by an applicant tracking system (ATS) such as Greenhouse, Lever or Ashby. The jobs are public, but they are spread across thousands of separate boards, each with its own URL format and data shape.

This article walks through the options for searching those boards together, and shows how to do it with one API call, from the Apify Console, from curl, Python and JavaScript, and from an AI agent through MCP. It also covers cost and the limitations you should know about before you build on top of it.

## The problem: jobs are spread across thousands of career sites

Most companies that hire through an ATS publish a public job board, for example:

- `job-boards.greenhouse.io/<company>`
- `jobs.lever.co/<company>`
- `jobs.ashbyhq.com/<company>`

Each of these boards has a public API or feed that returns the company's open jobs. That is convenient if you care about one company. It becomes tedious if you want to answer a question like "which companies posted remote data engineer jobs this week?", because you would need a list of boards, a client for each ATS, and a way to normalize titles, locations, salaries and dates.

Typical reasons people want this data:

- **Developers** building a niche job board, an alert bot or a dashboard.
- **Data and AI teams** that want structured hiring data as an input for analysis or for an agent.
- **Recruiters and sales teams** looking for companies that are hiring for a specific role, which is often a buying signal.

## Why job aggregators are not always enough

Job aggregators and large job boards are great for job seekers, and many have their own APIs or scrapers. But for programmatic use, first-party career-site data has some practical advantages:

- **Source of truth.** The ATS feed is what powers the company's own careers page. When the employer closes a job, it disappears from that feed.
- **Fewer reposts and duplicates.** Aggregated listings can be copied between sites, which makes deduplication harder.
- **Structured fields.** ATS feeds often include department, team, workplace type and sometimes salary ranges.
- **Direct links.** Each posting links to the employer's own page and application form.

The trade-off is coverage. No single ATS covers every employer, and ATS-based sources do not include jobs posted only on aggregators or social networks. Which source is better depends on your question.

## The approaches you can take

| Approach | Good for | Things to plan for |
| --- | --- | --- |
| Call each ATS API yourself | A small, known list of companies | Finding board slugs, handling each ATS's format, rate limits, scheduling |
| Build and maintain your own index | Full control at scale | Crawling infrastructure, storage, refresh logic, ongoing maintenance |
| Aggregator or job board APIs | Broad coverage including non-ATS jobs | Reposts, duplicates, different data model |
| A hosted search over many ATS boards | Cross-company search without infrastructure | Depends on the provider's coverage, freshness and pricing |

The rest of this article uses the last approach, with an Actor on Apify called [hiringdata-io/ats-job-search](https://apify.com/hiringdata-io/ats-job-search). It searches a pre-built index of company job boards on Greenhouse, Lever, Ashby, Workable, Recruitee and Personio.

## What the tool indexes

The index is built from public company job boards discovered through Common Crawl's public URL index, keeping boards that answer with open jobs. The boards are read from their public ATS APIs. At the last full build the board list had 14,187 boards: Greenhouse 4,645, Workable 3,116, Ashby 2,655, Personio 2,396, Recruitee 1,101 and Lever 274. The current index holds about 446,000 open jobs.

A search streams that index, applies your filters and returns the newest matching jobs first, usually in seconds.

## Input: the filters

All input fields are optional. Filters combine with AND; values inside one list combine with OR.

| Field | What it does |
| --- | --- |
| `keywords` | Title keywords or phrases; whole-word match on title, department and team |
| `excludeKeywords` | Drop titles containing any of these, e.g. `intern` |
| `searchInDescription` | Also match keywords in the first ~400 characters of the description |
| `locations` | Location text such as `London` or `Canada`; `US`, `UK`, `EU` expand to common names |
| `remoteOnly` | Only jobs marked remote or with "Remote" in a location |
| `postedWithinDays` | Only jobs first published in the last N days |
| `minSalary`, `salaryCurrency` | Only jobs with a disclosed salary above a threshold |
| `departments`, `seniority`, `employmentTypes` | Narrow by department, inferred seniority or employment type |
| `atsPlatforms` | Restrict to some of the six ATS platforms |
| `companies` | Live search of up to 200 specific companies instead of the index |
| `maxResults` | Maximum rows returned, newest first (default 20) |

Example input:

```json
{
  "keywords": ["data engineer", "analytics engineer"],
  "remoteOnly": true,
  "postedWithinDays": 14,
  "maxResults": 50
}
```

## Option 1: Apify Console

If you just want to try a search, open the Actor page, fill in the input form (keywords, locations, remote, posted within days, max results) and click **Start**. When the run finishes, the results appear as a table that you can download as JSON, CSV, Excel or XML. This is also the easiest way to check what the filters return before you write code.

## Option 2: API with curl

The synchronous endpoint runs the Actor and returns the dataset items in one request. Pass your token in the `Authorization` header rather than in the URL, so it does not end up in logs.

```bash
curl -X POST "https://api.apify.com/v2/acts/hiringdata-io~ats-job-search/run-sync-get-dataset-items" \
  -H "Authorization: Bearer $APIFY_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"keywords":["machine learning engineer"],"locations":["US"],"postedWithinDays":7,"maxResults":20}'
```

## Option 3: Python

```python
import os
from apify_client import ApifyClient

client = ApifyClient(os.environ["APIFY_TOKEN"])

run = client.actor("hiringdata-io/ats-job-search").call(run_input={
    "keywords": ["data engineer"],
    "remoteOnly": True,
    "maxResults": 5,
})

dataset_id = run.default_dataset_id if hasattr(run, "default_dataset_id") else run["defaultDatasetId"]
for job in client.dataset(dataset_id).iterate_items():
    print(job["title"], "@", job["company"], "|", job["location"], "|", job["jobUrl"])
```

I ran this search for remote "data engineer" jobs with `maxResults` set to 5 on 2026-12-17. Output:

```text
Run status: SUCCEEDED
Rows returned: 5
- Senior Data Engineer @ Motive | United States - Remote | United States | remote | 150000-200000 USD/year | greenhouse
- Senior Data Engineer (w/m/d) - deutschlandweit remote oder hybrid in Berlin @ Arsipa GmbH | Berlin | remote | recruitee
- Denodo Data Engineer @ NTT DATA, Europe & LATAM, Branch in USA, Inc. | LATAM | LATAM (Remote) | remote | greenhouse
- Data Engineer, People Innovation Labs @ OpenAI | San Francisco | US - Remote | 266000-385000 USD/year | ashby
- Data Engineer @ Blueprint Technologies | Washington, DC Metro Area (DMV) | Remote | remote | greenhouse
```

The run log reported 446,210 jobs in the index and 393 matches for this query; the 5 newest were returned.

## Option 4: JavaScript / Node.js

With Node.js 18 or newer you only need the built-in `fetch`:

```javascript
const res = await fetch(
  "https://api.apify.com/v2/acts/hiringdata-io~ats-job-search/run-sync-get-dataset-items",
  {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
      Authorization: `Bearer ${process.env.APIFY_TOKEN}`,
    },
    body: JSON.stringify({
      keywords: ["product designer"],
      remoteOnly: true,
      postedWithinDays: 30,
      maxResults: 5,
    }),
  }
);
const jobs = await res.json();
for (const job of jobs) console.log(job.title, "@", job.company, "|", job.ats);
```

## Option 5: AI agents through MCP

If you build agents, you can expose the Actor as a tool through the [Apify MCP server](https://docs.apify.com/mcp). Add this server URL to your MCP client:

```text
https://mcp.apify.com/?tools=hiringdata-io/ats-job-search
```

The server exposes the Actor as a tool named `hiringdata-io--ats-job-search`. Running Actors requires authentication, either by signing in with OAuth or by sending your Apify token as a bearer header. After that, a prompt such as "find 10 remote data engineer jobs posted this week" is translated into the JSON input above.

Two tips for agents: always set `maxResults`, because it caps the cost, and use `postedWithinDays` when the user asks for "new" or "recent" jobs.

## Output: what each row contains

Each row is one job. Key fields include `title`, `company`, `ats`, `jobUrl`, `applyUrl`, `location`, `locations`, `isRemote`, `workplaceType`, `department`, `team`, `seniority`, `salaryMin`, `salaryMax`, `salaryCurrency`, `salaryPeriod`, `postedAt`, `descriptionSnippet`, `boardUrl` and `indexedAt`. Emails and phone numbers in the description snippet are removed.

Here is one row from the run above (snippet shortened):

```json
{
  "title": "Senior Data Engineer",
  "company": "Motive",
  "ats": "greenhouse",
  "jobUrl": "https://job-boards.greenhouse.io/gomotive/jobs/8980059002",
  "location": "United States - Remote | United States",
  "isRemote": true,
  "workplaceType": "remote",
  "department": "Data",
  "seniority": "senior",
  "salaryMin": 150000,
  "salaryMax": 200000,
  "salaryCurrency": "USD",
  "salaryPeriod": "year",
  "postedAt": "2026-12-15T21:15:24+00:00",
  "indexedAt": "2026-12-15T21:35:11+00:00"
}
```

## Live mode for specific companies

If you care about particular employers and want up-to-the-minute results, pass `companies`. You can use company names, board URLs or `ats:slug` values such as `greenhouse:stripe`. The Actor then fetches those boards live and applies the same filters. For example, `companies: ["greenhouse:stripe"]` with no keywords returns all open jobs on that board.

## Cost

The Actor uses pay-per-event pricing: **$0.004 per job row returned**, or $4 per 1,000 jobs. A search that finds nothing has no job charge.

| Rows returned | Job charge |
| --- | --- |
| 5 | $0.02 |
| 20 (the default `maxResults`) | $0.08 |
| 100 | $0.40 |
| 1,000 | $4.00 |

Because you pay per returned row, `maxResults` is the simplest way to control cost. Your run's maximum charge limit is also respected.

## Limitations

Being clear about what a tool does not do matters as much as what it does:

- **ATS coverage.** It covers Greenhouse, Lever, Ashby, Workable, Recruitee and Personio. It does not cover Workday, iCIMS, SmartRecruiters, Taleo or custom in-house career sites, so large enterprises that use those systems will be missing.
- **Freshness.** The index was fully built on 2026-12-14 and is refreshed in 7 rolling shards, one shard per day. A given board can therefore be up to about a week old. Each row has an `indexedAt` timestamp, and `companies` gives live results for specific employers.
- **Salary.** Salary fields are filled only when the employer publishes a salary, either as a structured field or as a range in the description.
- **Search scope.** Keywords match the title, department and team, plus the description snippet if you enable `searchInDescription`, not the full job description.
- **Board coverage.** The index contains the boards that were discovered and validated. If a company is missing, you can still search it live with `companies` by passing its board URL.

## Wrapping up

If your question is about jobs on company career sites, searching the ATS boards directly gives you first-party, structured data with direct links. You can build that pipeline yourself, or use a hosted search. The examples in this article, including a CSV export script and MCP setup notes, are available as a small example project for [hiringdata-io/ats-job-search](https://apify.com/hiringdata-io/ats-job-search).

To try it, see [hiringdata-io/ats-job-search on Apify](https://apify.com/hiringdata-io/ats-job-search).

---

*Disclosure: this article was written by the developer of the ats-job-search Actor it describes, with the help of AI.*
