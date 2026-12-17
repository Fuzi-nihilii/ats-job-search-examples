#!/usr/bin/env python3
"""Search company career-site jobs with the Apify Actor hiringdata-io/ats-job-search.

Usage:
    export APIFY_TOKEN=...            # your Apify API token, never commit it
    python python/search_jobs.py
    python python/search_jobs.py --keywords "product designer" --remote --max-results 10

Cost: $0.004 per job row returned. With --max-results 5 the job charge is at most $0.02.
"""
from __future__ import annotations

import argparse
import json
import os
import sys
from pathlib import Path

from apify_client import ApifyClient

ACTOR_ID = "hiringdata-io/ats-job-search"


def get_field(obj, *names):
    """Read an attribute (apify-client 3.x models) or dict key (2.x) from a run object."""
    for name in names:
        if isinstance(obj, dict) and name in obj:
            return obj[name]
        if hasattr(obj, name):
            return getattr(obj, name)
    return None


def parse_args() -> argparse.Namespace:
    p = argparse.ArgumentParser(description="Search jobs across Greenhouse, Lever, Ashby and more.")
    p.add_argument("--keywords", nargs="*", default=["data engineer"], help="Title keywords")
    p.add_argument("--locations", nargs="*", default=[], help="Location text, e.g. London US")
    p.add_argument("--remote", action="store_true", help="Remote jobs only")
    p.add_argument("--posted-within-days", type=int, default=None, help="Only jobs posted in the last N days")
    p.add_argument("--max-results", type=int, default=5, help="Maximum job rows to return (caps the cost)")
    p.add_argument("--out", default="examples/python_output.json", help="Where to save the full JSON rows")
    return p.parse_args()


def main() -> int:
    args = parse_args()
    token = os.environ.get("APIFY_TOKEN")
    if not token:
        print("APIFY_TOKEN is not set. Export your Apify API token first.", file=sys.stderr)
        return 1

    run_input = {
        "keywords": args.keywords,
        "locations": args.locations,
        "remoteOnly": args.remote,
        "maxResults": args.max_results,
    }
    if args.posted_within_days is not None:
        run_input["postedWithinDays"] = args.posted_within_days

    client = ApifyClient(token)
    run = client.actor(ACTOR_ID).call(run_input=run_input)
    if run is None:
        print("The Actor run did not finish.", file=sys.stderr)
        return 1

    status = get_field(run, "status")
    dataset_id = get_field(run, "default_dataset_id", "defaultDatasetId")
    items = list(client.dataset(dataset_id).iterate_items())

    print(f"Run status: {status}")
    print(f"Input: {json.dumps(run_input)}")
    print(f"Rows returned: {len(items)}")
    for job in items:
        salary = ""
        if job.get("salaryMin") or job.get("salaryMax"):
            salary = f" | {job.get('salaryMin')}-{job.get('salaryMax')} {job.get('salaryCurrency') or ''}/{job.get('salaryPeriod') or ''}"
        remote = " | remote" if job.get("isRemote") else ""
        print(f"- {job.get('title')} @ {job.get('company')} | {job.get('location')}{remote}{salary} | {job.get('ats')} | {job.get('jobUrl')}")

    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(items, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"Saved full rows to {out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
