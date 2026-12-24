from __future__ import annotations

import argparse
import csv
import json
import sys
from dataclasses import asdict, dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Iterable, Mapping


@dataclass(frozen=True)
class Finding:
    row: int
    kind: str
    detail: str


@dataclass(frozen=True)
class Summary:
    rows: int
    valid_timestamps: int
    invalid_timestamps: int
    duplicate_timestamps: int
    out_of_order_pairs: int
    gaps_over_limit: int
    findings: tuple[Finding, ...]


def parse_timestamp(value: str) -> datetime:
    """Parse ISO-8601 timestamps; naive timestamps are interpreted as UTC."""
    candidate = value.strip()
    if candidate.endswith("Z"):
        candidate = candidate[:-1] + "+00:00"
    dt = datetime.fromisoformat(candidate)
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=timezone.utc)
    return dt.astimezone(timezone.utc)


def analyze_rows(rows: Iterable[Mapping[str, str]], *, timestamp_column: str = "timestamp",
                 max_gap_seconds: float | None = None) -> Summary:
    if max_gap_seconds is not None and max_gap_seconds <= 0:
        raise ValueError("max_gap_seconds must be positive")
    findings: list[Finding] = []
    seen: set[datetime] = set()
    previous: datetime | None = None
    valid = invalid = duplicates = out_of_order = gaps = count = 0
    for line, row in enumerate(rows, start=2):
        count += 1
        raw = row.get(timestamp_column)
        if raw is None or not raw.strip():
            invalid += 1
            findings.append(Finding(line, "missing_timestamp", f"column {timestamp_column!r} is empty"))
            continue
        try:
            current = parse_timestamp(raw)
        except (ValueError, OverflowError):
            invalid += 1
            findings.append(Finding(line, "invalid_timestamp", f"cannot parse {raw!r} as ISO-8601"))
            continue
        valid += 1
        if current in seen:
            duplicates += 1
            findings.append(Finding(line, "duplicate_timestamp", current.isoformat()))
        seen.add(current)
        if previous is not None:
            delta = (current - previous).total_seconds()
            if delta < 0:
                out_of_order += 1
                findings.append(Finding(line, "out_of_order", f"timestamp moved backward by {-delta:g} s"))
            elif max_gap_seconds is not None and delta > max_gap_seconds:
                gaps += 1
                findings.append(Finding(line, "large_gap", f"interval {delta:g} s exceeds {max_gap_seconds:g} s"))
        previous = current
    return Summary(count, valid, invalid, duplicates, out_of_order, gaps, tuple(findings))


def analyze_csv(path: Path, *, timestamp_column: str = "timestamp", max_gap_seconds: float | None = None) -> Summary:
    with path.open("r", encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle)
        if not reader.fieldnames or timestamp_column not in reader.fieldnames:
            raise ValueError(f"CSV must include a {timestamp_column!r} header")
        return analyze_rows(reader, timestamp_column=timestamp_column, max_gap_seconds=max_gap_seconds)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Check timestamp integrity in a telemetry CSV.")
    parser.add_argument("csv_file", type=Path)
    parser.add_argument("--timestamp-column", default="timestamp")
    parser.add_argument("--max-gap-seconds", type=float)
    args = parser.parse_args(argv)
    try:
        result = analyze_csv(args.csv_file, timestamp_column=args.timestamp_column,
                             max_gap_seconds=args.max_gap_seconds)
    except (OSError, UnicodeError, ValueError, csv.Error) as exc:
        print(f"telemetry-integrity: {exc}", file=sys.stderr)
        return 2
    payload = asdict(result)
    payload["findings"] = [asdict(item) for item in result.findings]
    print(json.dumps(payload, indent=2))
    return 1 if result.findings else 0


if __name__ == "__main__":
    raise SystemExit(main())
