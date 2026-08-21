"""
csv_tools.py — Deterministic CSV operations for the Fullfillment pipeline.

Usage:
    python execution/csv_tools.py --action dedupe --input .tmp/leads.csv --key email --output .tmp/leads_clean.csv
    python execution/csv_tools.py --action merge --input .tmp/a.csv .tmp/b.csv --output .tmp/merged.csv
    python execution/csv_tools.py --action filter --input .tmp/leads.csv --col status --value active --output .tmp/active.csv
    python execution/csv_tools.py --action split --input .tmp/leads.csv --chunk-size 100 --output .tmp/batch

Actions:
    dedupe  — Remove duplicate rows based on a key column (keeps first occurrence)
    merge   — Merge multiple CSVs column-wise (same row count) or row-wise (same columns)
    filter  — Keep only rows where a column matches a value
    split   — Split a large CSV into chunks of N rows

Inputs:
    --input     Path(s) to input CSV file(s)
    --output    Path for output file (or prefix for split)
    --action    One of: dedupe, merge, filter, split
    --key       Column name for dedupe
    --col       Column name for filter
    --value     Value to match for filter
    --chunk-size  Rows per chunk for split (default: 100)

Outputs:
    Processed CSV at --output path. Reports row counts to stdout.
"""

import argparse
import csv
import os
import sys
from pathlib import Path


def load_csv(path: str) -> tuple[list[dict], list[str]]:
    """Load a CSV and return (rows, fieldnames)."""
    with open(path, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        fieldnames = reader.fieldnames or []
        rows = list(reader)
    return rows, list(fieldnames)


def save_csv(rows: list[dict], fieldnames: list[str], path: str) -> None:
    """Save rows to CSV, creating parent dirs if needed."""
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(rows)


def action_dedupe(input_path: str, key: str, output_path: str) -> None:
    rows, fieldnames = load_csv(input_path)
    seen = set()
    deduped = []
    for row in rows:
        val = row.get(key, "").strip().lower()
        if val and val not in seen:
            seen.add(val)
            deduped.append(row)
    save_csv(deduped, fieldnames, output_path)
    print(f"Dedupe: {len(rows)} in → {len(deduped)} out (removed {len(rows) - len(deduped)} duplicates on '{key}')")


def action_merge(input_paths: list[str], output_path: str) -> None:
    """Row-wise merge: stack CSVs with matching columns."""
    all_rows = []
    fieldnames = None
    for path in input_paths:
        rows, fields = load_csv(path)
        if fieldnames is None:
            fieldnames = fields
        all_rows.extend(rows)
    save_csv(all_rows, fieldnames or [], output_path)
    print(f"Merge: {len(input_paths)} files → {len(all_rows)} total rows")


def action_filter(input_path: str, col: str, value: str, output_path: str) -> None:
    rows, fieldnames = load_csv(input_path)
    filtered = [r for r in rows if r.get(col, "").strip().lower() == value.strip().lower()]
    save_csv(filtered, fieldnames, output_path)
    print(f"Filter '{col}' == '{value}': {len(rows)} in → {len(filtered)} out")


def action_split(input_path: str, chunk_size: int, output_prefix: str) -> None:
    rows, fieldnames = load_csv(input_path)
    chunks = [rows[i:i + chunk_size] for i in range(0, len(rows), chunk_size)]
    for i, chunk in enumerate(chunks, 1):
        out = f"{output_prefix}_{i:03d}.csv"
        save_csv(chunk, fieldnames, out)
    print(f"Split: {len(rows)} rows → {len(chunks)} files of up to {chunk_size} rows each")


def main():
    parser = argparse.ArgumentParser(description="CSV utility operations")
    parser.add_argument("--action", required=True, choices=["dedupe", "merge", "filter", "split"])
    parser.add_argument("--input", nargs="+", required=True, help="Input CSV path(s)")
    parser.add_argument("--output", required=True, help="Output path or prefix")
    parser.add_argument("--key", help="Column key for dedupe")
    parser.add_argument("--col", help="Column name for filter")
    parser.add_argument("--value", help="Value to match for filter")
    parser.add_argument("--chunk-size", type=int, default=100, help="Rows per chunk for split")
    args = parser.parse_args()

    if args.action == "dedupe":
        if not args.key:
            print("Error: --key required for dedupe", file=sys.stderr)
            sys.exit(1)
        action_dedupe(args.input[0], args.key, args.output)

    elif args.action == "merge":
        action_merge(args.input, args.output)

    elif args.action == "filter":
        if not args.col or not args.value:
            print("Error: --col and --value required for filter", file=sys.stderr)
            sys.exit(1)
        action_filter(args.input[0], args.col, args.value, args.output)

    elif args.action == "split":
        action_split(args.input[0], args.chunk_size, args.output)


if __name__ == "__main__":
    main()
