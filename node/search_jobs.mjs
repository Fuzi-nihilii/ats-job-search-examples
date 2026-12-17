#!/usr/bin/env node
// Search company career-site jobs with the Apify Actor hiringdata-io/ats-job-search.
// Uses only built-in fetch (Node.js 18+), no dependencies.
//
// Usage:
//   export APIFY_TOKEN=...     # your Apify API token, never commit it
//   node node/search_jobs.mjs
//   node node/search_jobs.mjs --keywords "product designer" --locations London --max-results 10
//
// Cost: $0.004 per job row returned. With --max-results 5 the job charge is at most $0.02.

import { writeFile, mkdir } from "node:fs/promises";
import { dirname } from "node:path";

const ACTOR = "hiringdata-io~ats-job-search";

function parseArgs(argv) {
  const opts = { keywords: [], locations: [], remote: false, postedWithinDays: null, maxResults: 5, out: "examples/node_output.json" };
  for (let i = 0; i < argv.length; i++) {
    const a = argv[i];
    const next = () => argv[++i];
    if (a === "--keywords") while (argv[i + 1] && !argv[i + 1].startsWith("--")) opts.keywords.push(next());
    else if (a === "--locations") while (argv[i + 1] && !argv[i + 1].startsWith("--")) opts.locations.push(next());
    else if (a === "--remote") opts.remote = true;
    else if (a === "--posted-within-days") opts.postedWithinDays = Number(next());
    else if (a === "--max-results") opts.maxResults = Number(next());
    else if (a === "--out") opts.out = next();
    else {
      console.error(`Unknown argument: ${a}`);
      process.exit(1);
    }
  }
  if (opts.keywords.length === 0) opts.keywords = ["data engineer"];
  return opts;
}

async function main() {
  const token = process.env.APIFY_TOKEN;
  if (!token) {
    console.error("APIFY_TOKEN is not set. Export your Apify API token first.");
    process.exit(1);
  }
  const opts = parseArgs(process.argv.slice(2));
  const input = {
    keywords: opts.keywords,
    locations: opts.locations,
    remoteOnly: opts.remote,
    maxResults: opts.maxResults,
  };
  if (opts.postedWithinDays !== null) input.postedWithinDays = opts.postedWithinDays;

  // Runs the Actor and returns the dataset items in one HTTP call.
  const url = `https://api.apify.com/v2/acts/${ACTOR}/run-sync-get-dataset-items`;
  const res = await fetch(url, {
    method: "POST",
    headers: { "Content-Type": "application/json", Authorization: `Bearer ${token}` },
    body: JSON.stringify(input),
  });
  if (!res.ok) {
    console.error(`Request failed: HTTP ${res.status} ${await res.text()}`);
    process.exit(1);
  }
  const jobs = await res.json();

  console.log(`Input: ${JSON.stringify(input)}`);
  console.log(`Rows returned: ${jobs.length}`);
  for (const job of jobs) {
    const salary = job.salaryMin || job.salaryMax
      ? ` | ${job.salaryMin}-${job.salaryMax} ${job.salaryCurrency ?? ""}/${job.salaryPeriod ?? ""}`
      : "";
    const remote = job.isRemote ? " | remote" : "";
    console.log(`- ${job.title} @ ${job.company} | ${job.location}${remote}${salary} | ${job.ats} | ${job.jobUrl}`);
  }

  await mkdir(dirname(opts.out), { recursive: true });
  await writeFile(opts.out, JSON.stringify(jobs, null, 2));
  console.log(`Saved full rows to ${opts.out}`);
}

main().catch((err) => {
  console.error(err);
  process.exit(1);
});
