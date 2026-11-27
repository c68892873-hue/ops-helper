"""ops-helper: quick health and certificate sweep over the services you care about."""

from __future__ import annotations

import argparse
import json
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from .checks import Result, check
from .config import ConfigError, load_targets


def render_table(results: list[Result]) -> str:
    rows = [("NAME", "STATUS", "LATENCY", "CERT", "NOTES")]
    for r in results:
        rows.append(
            (
                r.target.name,
                "ok" if r.ok else (str(r.status) if r.status else "down"),
                f"{r.latency_ms} ms" if r.latency_ms is not None else "-",
                f"{r.cert_days_left}d" if r.cert_days_left is not None else "-",
                r.error or ", ".join(r.warnings),
            )
        )
    widths = [max(len(row[i]) for row in rows) for i in range(len(rows[0]))]
    return "\n".join("  ".join(cell.ljust(widths[i]) for i, cell in enumerate(row)).rstrip() for row in rows) + "\n"


def to_json(results: list[Result]) -> str:
    return json.dumps(
        [
            {
                "name": r.target.name,
                "url": r.target.url,
                "ok": r.ok,
                "status": r.status,
                "latency_ms": r.latency_ms,
                "cert_days_left": r.cert_days_left,
                "error": r.error,
                "warnings": r.warnings,
            }
            for r in results
        ],
        indent=2,
    )


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(prog="ops-helper", description=__doc__)
    p.add_argument("-c", "--config", type=Path, default=Path("targets.json"))
    p.add_argument("-t", "--tag", help="only check targets with this tag")
    p.add_argument("--json", action="store_true", help="machine-readable output")
    p.add_argument("-j", "--jobs", type=int, default=8, help="parallel checks (default 8)")
    args = p.parse_args(argv)

    try:
        targets = load_targets(args.config, args.tag)
    except ConfigError as e:
        print(f"ops-helper: {e}", file=sys.stderr)
        return 2
    if not targets:
        print("ops-helper: no targets", file=sys.stderr)
        return 2

    with ThreadPoolExecutor(max_workers=max(1, args.jobs)) as pool:
        results = list(pool.map(check, targets))

    sys.stdout.write(to_json(results) + "\n" if args.json else render_table(results))
    return 0 if all(r.ok for r in results) else 1


if __name__ == "__main__":
    raise SystemExit(main())
