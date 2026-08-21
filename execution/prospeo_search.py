"""
prospeo_search.py — Company and person search via Prospeo for the Fullfillment pipeline.

Used as part of the list-building waterfall in directives/list_builder.md:
Clay (primary) -> GetLeads (secondary) -> Prospeo (tertiary, this script).

Two modes, mirroring Prospeo's two documented endpoints:
    company  -> POST /search-company  (30M+ company database)
    person   -> POST /search-person   (people + their company, for contact pulls)

Usage:
    python execution/prospeo_search.py --mode company --filters '{"company_industry":{"include":["Computer Software"]},"company_headcount_custom":{"min":11,"max":200}}'
    python execution/prospeo_search.py --mode company --filters-file .tmp/filters.json --page 1 --output .tmp/prospeo_companies.json
    python execution/prospeo_search.py --mode person --filters '{"person_job_title":{"include":["VP Sales","Head of Sales"]},"company_domain":{"include":["example.com"]}}'

Filters are passed straight through as Prospeo's documented filter JSON (see
skills/prospeo-search-api/SKILL.md for the person-search filter reference) — this
script does not reshape or validate filter contents, it just calls the API.

Cost: 1 credit per search request that returns >=1 result (identical repeat searches
within 30 days are free, marked "free": true in the response). 25 results per page,
1000 pages max (25,000 results) per distinct filter set. Rate limit: ~2-2.5 req/sec —
this script sleeps 450ms between paginated calls automatically.

Inputs:
    --mode          'company' or 'search-company' -> company search; 'person' or
                    'search-person' -> person search — required
    --filters       Filter JSON as a string (Prospeo's documented schema)
    --filters-file  Path to a JSON file with the filters object (alternative to --filters)
    --page          Page number, 1-1000 (default: 1)
    --all-pages     Fetch every page up to total_page (respects the 450ms pacing) instead of just --page
    --output        Path to save JSON results (optional; prints to stdout if not set)

Outputs:
    JSON object: {mode, page(s), total_count, results: [...]}
    Saves to --output if provided, else prints to stdout.
"""

import argparse
import json
import os
import sys
import time
from datetime import datetime
from pathlib import Path

import requests
from dotenv import load_dotenv

load_dotenv()

API_BASE = "https://api.prospeo.io"
PACING_SECONDS = 0.45  # ~2.2 req/sec, under Prospeo's 2-2.5 req/sec limit


def get_api_key() -> str:
    key = os.environ.get("PROSPEO_API_KEY", "")
    if not key:
        raise ValueError("PROSPEO_API_KEY not set in .env — add it before running this script")
    return key


def _endpoint_for(mode: str) -> str:
    if mode in ("company", "search-company"):
        return "/search-company"
    if mode in ("person", "search-person"):
        return "/search-person"
    raise ValueError(f"Unknown mode '{mode}' — use 'company' or 'person'")


def _post(endpoint: str, filters: dict, page: int, retry: int = 0) -> dict:
    resp = requests.post(
        f"{API_BASE}{endpoint}",
        headers={"X-KEY": get_api_key(), "Content-Type": "application/json"},
        json={"filters": filters, "page": page},
        timeout=30,
    )
    if resp.status_code == 429 and retry < 5:
        backoff = min(2 * (2 ** retry), 60)
        print(f"Rate limited, backing off {backoff}s...", file=sys.stderr)
        time.sleep(backoff)
        return _post(endpoint, filters, page, retry + 1)
    if resp.status_code != 200:
        raise RuntimeError(f"Prospeo {endpoint} failed — status {resp.status_code}: {resp.text[:500]}")
    data = resp.json()
    if data.get("error"):
        raise RuntimeError(f"Prospeo {endpoint} returned an error: {data.get('message', 'unknown error')}")
    return data


def search(mode: str, filters: dict, page: int, all_pages: bool) -> dict:
    endpoint = _endpoint_for(mode)
    first = _post(endpoint, filters, page)
    results = first.get("results", [])
    pagination = first.get("pagination", {})
    total_page = pagination.get("total_page", 1)

    pages_fetched = [page]
    if all_pages and total_page > page:
        for p in range(page + 1, total_page + 1):
            time.sleep(PACING_SECONDS)
            data = _post(endpoint, filters, p)
            results.extend(data.get("results", []))
            pages_fetched.append(p)

    return {
        "total_count": pagination.get("total_count", len(results)),
        "total_page": total_page,
        "pages_fetched": pages_fetched,
        "results": results,
    }


def main():
    parser = argparse.ArgumentParser(description="Prospeo company/person search")
    parser.add_argument("--mode", required=True, choices=["company", "person", "search-company", "search-person"])
    parser.add_argument("--filters", help="Filters as a JSON string")
    parser.add_argument("--filters-file", help="Path to a JSON file containing the filters object")
    parser.add_argument("--page", type=int, default=1, help="Page number (default: 1)")
    parser.add_argument("--all-pages", action="store_true", help="Fetch every page (paced at 450ms) instead of just --page")
    parser.add_argument("--output", help="Output JSON path (optional)")
    args = parser.parse_args()

    if not args.filters and not args.filters_file:
        print("Error: provide --filters (JSON string) or --filters-file (path to JSON)", file=sys.stderr)
        sys.exit(1)

    if args.filters_file:
        filters = json.loads(Path(args.filters_file).read_text())
    else:
        filters = json.loads(args.filters)

    try:
        result = search(args.mode, filters, args.page, args.all_pages)
    except Exception as e:
        print(f"Error: Prospeo {args.mode} search failed — {e}", file=sys.stderr)
        sys.exit(1)

    output_data = {
        "mode": args.mode,
        "fetched_at": datetime.utcnow().isoformat() + "Z",
        **result,
    }

    if args.output:
        Path(args.output).parent.mkdir(parents=True, exist_ok=True)
        with open(args.output, "w", encoding="utf-8") as f:
            json.dump(output_data, f, indent=2, ensure_ascii=False)
        print(f"Saved {len(result['results'])} results ({result['total_count']} total available) to {args.output}")
    else:
        print(json.dumps(output_data, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
