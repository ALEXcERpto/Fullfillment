"""
exa_search.py — Web search via Exa AI for the Fullfillment pipeline.

Usage:
    python execution/exa_search.py --query "Acme Corp funding 2025" --count 5
    python execution/exa_search.py --query "SaaS competitors to HubSpot" --count 10 --output .tmp/results.json
    python execution/exa_search.py --query "site:linkedin.com/company acme" --count 1 --type neural

Cost: ~$0.01 per search call. Always test with --count 1 before running batches.

Inputs:
    --query     Search query string (required)
    --count     Number of results to return (default: 5, max: 10 for cost control)
    --output    Path to save JSON results (optional; prints to stdout if not set)
    --type      Search type: 'neural' (semantic) or 'keyword' (default: neural)
    --include-domains   Comma-separated domains to include (e.g., "linkedin.com,crunchbase.com")
    --start-date  Filter results from date (YYYY-MM-DD)

Outputs:
    JSON array of results: [{title, url, publishedDate, author, score, text}]
    Saves to --output if provided, else prints to stdout.
"""

import argparse
import json
import os
import sys
from datetime import datetime
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()


def get_api_key() -> str:
    key = os.environ.get("EXA_API_KEY", "")
    if not key:
        raise ValueError("EXA_API_KEY not set in .env — add it before running this script")
    return key


def search(query: str, count: int, search_type: str, include_domains: list[str], start_date: str | None) -> list[dict]:
    try:
        from exa_py import Exa
    except ImportError:
        print("Error: exa_py not installed. Run: pip install exa-py", file=sys.stderr)
        sys.exit(1)

    client = Exa(api_key=get_api_key())

    kwargs: dict = {
        "num_results": count,
        "type": search_type,
        "text": True,
    }
    if include_domains:
        kwargs["include_domains"] = include_domains
    if start_date:
        kwargs["start_published_date"] = start_date

    response = client.search_and_contents(query, **kwargs)

    results = []
    for r in response.results:
        results.append({
            "title": r.title or "",
            "url": r.url or "",
            "published_date": r.published_date or "",
            "author": r.author or "",
            "score": round(r.score, 4) if r.score else 0.0,
            "text": (r.text or "")[:2000],  # cap text to avoid huge files
        })
    return results


def main():
    parser = argparse.ArgumentParser(description="Exa AI web search")
    parser.add_argument("--query", required=True, help="Search query")
    parser.add_argument("--count", type=int, default=5, help="Number of results (default: 5)")
    parser.add_argument("--output", help="Output JSON path (optional)")
    parser.add_argument("--type", choices=["neural", "keyword"], default="neural", help="Search type")
    parser.add_argument("--include-domains", help="Comma-separated domains to include")
    parser.add_argument("--start-date", help="Filter from date (YYYY-MM-DD)")
    args = parser.parse_args()

    # Cap count to avoid runaway costs
    if args.count > 10:
        print(f"Warning: capping --count at 10 to control costs (requested {args.count})", file=sys.stderr)
        args.count = 10

    include_domains = [d.strip() for d in args.include_domains.split(",")] if args.include_domains else []

    try:
        results = search(
            query=args.query,
            count=args.count,
            search_type=args.type,
            include_domains=include_domains,
            start_date=args.start_date,
        )
    except Exception as e:
        print(f"Error: search failed — {e}", file=sys.stderr)
        sys.exit(1)

    output_data = {
        "query": args.query,
        "count": len(results),
        "fetched_at": datetime.utcnow().isoformat() + "Z",
        "results": results,
    }

    if args.output:
        Path(args.output).parent.mkdir(parents=True, exist_ok=True)
        with open(args.output, "w", encoding="utf-8") as f:
            json.dump(output_data, f, indent=2, ensure_ascii=False)
        print(f"Saved {len(results)} results to {args.output}")
    else:
        print(json.dumps(output_data, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
