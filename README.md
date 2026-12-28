# SQLite Schema Audit

A dependency-free Python CLI for detecting schema drift between two SQLite
databases. Useful for checking migration outputs, test fixtures and local
database backups before deployment.

## Features

- Opens both databases in read-only mode.
- Compares user-defined tables, indexes, views and triggers.
- Reports added, removed and changed schema objects.
- Supports human-readable and machine-readable JSON output.
- Does not query or compare application data.

## Requirements

Python 3.10 or later. No third-party packages required.

## Quick start

Run from the project directory:

```bash
python schema_audit.py baseline.db candidate.db
python schema_audit.py baseline.db candidate.db --json
```

Create two sample databases using Python:

```python
import sqlite3

with sqlite3.connect("baseline.db") as db:
    db.execute("CREATE TABLE customers (id INTEGER PRIMARY KEY)")

with sqlite3.connect("candidate.db") as db:
    db.execute("CREATE TABLE customers (id INTEGER PRIMARY KEY, name TEXT)")
```

Expected text output:

```text
CHANGED table customers
  Before: CREATE TABLE customers (id INTEGER PRIMARY KEY)
  After:  CREATE TABLE customers (id INTEGER PRIMARY KEY, name TEXT)
```

Use new filenames or delete only the disposable sample databases before rerunning
this example.

## Exit codes

| Code | Meaning |
| --- | --- |
| 0 | No differences detected |
| 1 | Schema differences detected |
| 2 | Invalid arguments or database access error |

## How it works

The tool compares the stored SQLite schema definitions by object type and name.
Internal SQLite objects are excluded. The comparison is intentionally textual:
SQL formatting or different but equivalent definitions can be reported as drift.
It is not a semantic SQL equivalence checker, migration generator or data diff.
Read-only mode prevents database writes by the tool; use stable snapshots for a
consistent comparison if other processes are modifying the databases.

## Development

```bash
python -m unittest discover -s tests -v
```

Contributions, bug reports and improvements are welcome. See [CONTRIBUTING.md](CONTRIBUTING.md).

## License

MIT. See [LICENSE](LICENSE).
