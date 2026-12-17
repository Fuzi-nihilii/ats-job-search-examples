#!/usr/bin/env python3
"""Export career-site job search results to CSV.

Two modes:
  1. Convert a JSON file saved by search_jobs.py / search_jobs.mjs (no cost):
       python python/export_csv.py --from-json examples/python_output.json --out jobs.csv
  2. Run a new search and write the CSV directly (costs $0.004 per returned job):
       export APIFY_TOKEN=...
       python python/export_csv.py --keywords "data engineer" --remote --max-results 5 --out jobs.csv
"""
from __future__ import annotations

import argparse
import csv
import json
import os
import sys
from pathlib import Path

ACTOR_ID = "hiringdata-io/ats-job-search"

COLUMNS = [
    "title", "company", "ats", "location", "isRemote", "workplaceType", "department",
    "seniority", "employmentType", "salaryMin", "salaryMax", "salaryCurrency", "salaryPeriod",
    "postedAt", "jobUrl", "applyUrl", "boardUrl", "indexedAt",
]


def get_field(obj, *names):
    for name in names:
        if isinstance(obj, dict) and name in obj:
            return obj[name]
        if hasattr(obj, name):
            return getattr(obj, name)
    return None


def run_search(args: argparse.Namespace) -> list[dict]:
    from apify_client import ApifyClient  # imported here so --from-json works without the package

    token = os.environ.get("APIFY_TOKEN")
    if not token:
        sys.exit("APIFY_TOKEN is not set. Export your Apify API token first.")
    run_input = {"keywords": args.keywords, "locations": args.locations, "remoteOnly": args.remote,
                 "maxResults": args.max_results}
    if args.posted_within_days is not None:
        run_input["postedWithinDays"] = args.posted_within_days
    client = ApifyClient(token)
    run = client.actor(ACTOR_ID).call(run_input=run_input)
    if run is None:
        sys.exit("The Actor run did not finish.")
    return list(client.dataset(get_field(run, "default_dataset_id", "defaultDatasetId")).iterate_items())


def cell(value):
    if isinstance(value, (list, dict)):
        return json.dumps(value, ensure_ascii=False)
    return "" if value is None else value


def main() -> int:
    p = argparse.ArgumentParser(description="Export job search results to CSV.")
    p.add_argument("--from-json", help="Convert an existing JSON result file instead of running a search")
    p.add_argument("--keywords", nargs="*", default=["data engineer"])
    p.add_argument("--locations", nargs="*", default=[])
    p.add_argument("--remote", action="store_true")
    p.add_argument("--posted-within-days", type=int, default=None)
    p.add_argument("--max-results", type=int, default=5)
    p.add_argument("--out", default="jobs.csv")
    args = p.parse_args()

    if args.from_json:
        jobs = json.loads(Path(args.from_json).read_text(encoding="utf-8"))
    else:
        jobs = run_search(args)

    with open(args.out, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(COLUMNS)
        for job in jobs:
            writer.writerow([cell(job.get(c)) for c in COLUMNS])
    print(f"Wrote {len(jobs)} rows to {args.out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
