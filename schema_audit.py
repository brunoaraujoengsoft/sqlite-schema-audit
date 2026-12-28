"""Read-only, deterministic comparison of SQLite schema definitions."""

import argparse
import json
import sqlite3
import sys
from pathlib import Path


def snapshot(path):
    """Return user-defined schema objects, without reading application rows."""
    uri = Path(path).expanduser().resolve().as_uri() + "?mode=ro"
    connection = sqlite3.connect(uri, uri=True)
    try:
        connection.execute("PRAGMA query_only = ON")
        rows = connection.execute(
            """SELECT type, name, tbl_name, sql
               FROM sqlite_schema
               WHERE name NOT GLOB 'sqlite_*' AND sql IS NOT NULL
               ORDER BY type, name"""
        ).fetchall()
    finally:
        connection.close()
    return {
        (kind, name): {"type": kind, "name": name, "table": table, "sql": sql}
        for kind, name, table, sql in rows
    }


def compare(left, right):
    """Describe objects added, removed or changed from left to right."""
    return {
        "added": [right[key] for key in sorted(right.keys() - left.keys())],
        "removed": [left[key] for key in sorted(left.keys() - right.keys())],
        "changed": [
            {"before": left[key], "after": right[key]}
            for key in sorted(left.keys() & right.keys())
            if left[key] != right[key]
        ],
    }


def format_text(report):
    if not any(report.values()):
        return "No schema differences found."
    lines = []
    for status in ("added", "removed", "changed"):
        for entry in report[status]:
            obj = entry["after"] if status == "changed" else entry
            lines.append(f"{status.upper():7} {obj['type']} {obj['name']}")
            if status == "changed":
                lines.extend([
                    f"  Before: {entry['before']['sql']}",
                    f"  After:  {entry['after']['sql']}",
                ])
            else:
                lines.append(f"  {obj['sql']}")
    return "\n".join(lines)


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="Compare two SQLite database schema definitions read-only."
    )
    parser.add_argument("baseline", help="Baseline SQLite database")
    parser.add_argument("candidate", help="Candidate SQLite database")
    parser.add_argument("--json", action="store_true", help="Output JSON")
    args = parser.parse_args(argv)
    try:
        report = compare(snapshot(args.baseline), snapshot(args.candidate))
    except (sqlite3.Error, OSError, ValueError) as error:
        print(f"schema-audit: {error}", file=sys.stderr)
        return 2
    print(json.dumps(report, indent=2, ensure_ascii=False) if args.json
          else format_text(report))
    return 1 if any(report.values()) else 0


if __name__ == "__main__":
    raise SystemExit(main())
