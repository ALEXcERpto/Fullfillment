"""
spider_scrape.py — Site mapping and page scraping via spider.cloud for the Fullfillment pipeline.

Replaces the Firecrawl MCP tools (firecrawl_map / firecrawl_scrape) referenced across
this project's directives and skills. Same "map before scrape" cost-control pattern:
run --mode map first to see site structure, then --mode scrape on the specific pages
that matter — never scrape a whole site page-by-page without mapping first.

Usage:
    python execution/spider_scrape.py --mode map --url "https://example.com" --limit 50
    python execution/spider_scrape.py --mode scrape --url "https://example.com/pricing"
    python execution/spider_scrape.py --mode scrape --url "https://example.com/about" --output .tmp/about.json

Cost: ~$0.0001 per page (spider.cloud pay-as-you-go, no credit multipliers for JS/proxy/AI).
Cheap enough that per-call cost gating isn't critical, but still map before you scrape —
that's about controlling which pages you bother fetching, not just dollars.

Inputs:
    --mode      'map' (list links on a site, cheap) or 'scrape' (full page content) — required
    --url       Target URL — required
    --limit     Max links to return in map mode (default: 50)
    --output    Path to save JSON results (optional; prints to stdout if not set)

Outputs:
    map mode:    JSON array of links found on the site: [{url}, ...]
    scrape mode: JSON object with page content: {url, status, content (markdown), error}
    Saves to --output if provided, else prints to stdout.
"""

import argparse
import json
import os
import sys
from datetime import datetime
from pathlib import Path

import requests
from dotenv import load_dotenv

load_dotenv()

API_BASE = "https://api.spider.cloud"


def get_api_key() -> str:
    key = os.environ.get("SPIDER_API_KEY", "")
    if not key:
        raise ValueError("SPIDER_API_KEY not set in .env — add it before running this script")
    return key


def _post(endpoint: str, payload: dict) -> dict:
    resp = requests.post(
        f"{API_BASE}{endpoint}",
        headers={
            "Authorization": f"Bearer {get_api_key()}",
            "Content-Type": "application/json",
        },
        json=payload,
        timeout=60,
    )
    if resp.status_code != 200:
        raise RuntimeError(f"spider.cloud {endpoint} failed — status {resp.status_code}: {resp.text[:500]}")
    return resp.json()


def map_site(url: str, limit: int) -> list[dict]:
    """Cheap link discovery — the equivalent of firecrawl_map. Run this before scrape."""
    data = _post("/links", {"url": url, "limit": limit})
    links = data if isinstance(data, list) else data.get("links", data.get("data", []))
    return [{"url": item.get("url", item) if isinstance(item, dict) else item} for item in links]


def scrape_page(url: str) -> dict:
    """Single-page content extraction as clean markdown — the equivalent of firecrawl_scrape."""
    data = _post("/scrape", {"url": url, "return_format": "markdown"})
    result = data[0] if isinstance(data, list) and data else data
    return {
        "url": result.get("url", url),
        "status": result.get("status"),
        "content": result.get("content", ""),
        "error": result.get("error"),
    }


def main():
    parser = argparse.ArgumentParser(description="spider.cloud site mapping and page scraping")
    parser.add_argument("--mode", required=True, choices=["map", "scrape"], help="map (links) or scrape (page content)")
    parser.add_argument("--url", required=True, help="Target URL")
    parser.add_argument("--limit", type=int, default=50, help="Max links to return in map mode (default: 50)")
    parser.add_argument("--output", help="Output JSON path (optional)")
    args = parser.parse_args()

    try:
        if args.mode == "map":
            result = map_site(args.url, args.limit)
        else:
            result = scrape_page(args.url)
    except Exception as e:
        print(f"Error: spider.cloud {args.mode} failed — {e}", file=sys.stderr)
        sys.exit(1)

    output_data = {
        "mode": args.mode,
        "url": args.url,
        "fetched_at": datetime.utcnow().isoformat() + "Z",
        "result": result,
    }

    if args.output:
        Path(args.output).parent.mkdir(parents=True, exist_ok=True)
        with open(args.output, "w", encoding="utf-8") as f:
            json.dump(output_data, f, indent=2, ensure_ascii=False)
        print(f"Saved {args.mode} result to {args.output}")
    else:
        print(json.dumps(output_data, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
