# Using the job search from an AI agent (MCP)

[hiringdata-io/ats-job-search](https://apify.com/hiringdata-io/ats-job-search) can be exposed as a tool to any MCP client (Claude, Cursor, VS Code, and others) through the hosted [Apify MCP server](https://docs.apify.com/mcp).

## 1. Add the server to your MCP client

To load this Actor as its own tool, point the client at:

```
https://mcp.apify.com/?tools=hiringdata-io/ats-job-search
```

The server exposes the Actor as a tool named `hiringdata-io--ats-job-search`.

Example client configuration (remote server with your API token in a header):

```json
{
  "mcpServers": {
    "apify-ats-jobs": {
      "url": "https://mcp.apify.com/?tools=hiringdata-io/ats-job-search",
      "headers": {
        "Authorization": "Bearer <APIFY_TOKEN>"
      }
    }
  }
}
```

Many clients can sign in with OAuth instead, so the token does not have to be stored in the config. Running Actors always requires authentication. See the [Apify MCP docs](https://docs.apify.com/mcp) for client-specific setup.

If you use the default server URL `https://mcp.apify.com` instead, the agent gets general tools such as `search-actors`, `fetch-actor-details` and `call-actor`, and can find and run this Actor by name.

## 2. Ask in plain language

Example prompts:

- "Find 10 remote data engineer jobs posted in the last 7 days."
- "Which companies in Berlin are hiring senior product designers right now? Return up to 20."
- "Get all open jobs on the Stripe Greenhouse board."

The agent translates this into the Actor input, for example:

```json
{
  "keywords": ["data engineer"],
  "remoteOnly": true,
  "postedWithinDays": 7,
  "maxResults": 10
}
```

## 3. Read the results

Depending on the tool used, the run may return the job rows directly, or return a run status and a dataset ID. In the second case the agent reads the rows with `get-dataset-items` using that `datasetId`.

## Tips for agents

- Always set `maxResults`. You pay $0.004 per returned job, so `maxResults` is also a cost cap.
- Use `postedWithinDays` for "new" or "recent" jobs.
- Use `companies` (names, board URLs or `ats:slug` such as `greenhouse:stripe`) when you need live, up-to-the-minute results for specific companies.
- Each row includes `jobUrl` and `applyUrl`, so the agent can cite the employer's own posting.

## Cost

$0.004 per job row returned ($4 per 1,000 jobs). A search with no matches has no job charge. 10 rows cost $0.04.
