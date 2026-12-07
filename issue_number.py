#!/usr/bin/env python3
"""Issue numbering for SJR's PHYSICS DAILY.

One issue per calendar day, dated in IST (Asia/Kolkata, UTC+05:30).
VOL. 1, NO. 1 is 5 December 2026.

    $ python tools/issue_number.py
    VOL. 1, NO. 3

    $ python tools/issue_number.py --date 2026-12-05
    VOL. 1, NO. 1

    $ python tools/issue_number.py --json
    {"date": "2026-12-07", "volume": 1, "number": 3, "days_since_volume_start": 2}

Numbering restarts at 1 when a new volume begins: add a row to VOLUMES with
the volume number and the date of its first issue. The date may be any date
the paper actually published on -- the tool counts calendar days, so a
skipped day still consumes a number. If a volume ever has gaps and must be
numbered by published issues instead, pass --from-file with the list of
published dates.
"""
from __future__ import annotations

import argparse
import json
import sys
from datetime import date, datetime, timedelta, timezone

IST = timezone(timedelta(hours=5, minutes=30), "IST")

# (volume, date of that volume's issue 1, number of that first issue)
VOLUMES: list[tuple[int, date, int]] = [
    (1, date(2026, 12, 5), 1),
]


def ist_today() -> date:
    """Today's date in IST, regardless of the host timezone."""
    return datetime.now(tz=IST).date()


def issue_for(when: date) -> tuple[int, int, int]:
    """Return (volume, number, days since that volume's first issue)."""
    chosen = None
    for vol, start, first_no in sorted(VOLUMES, key=lambda v: v[1]):
        if when >= start:
            chosen = (vol, start, first_no)
    if chosen is None:
        first = min(v[1] for v in VOLUMES)
        raise SystemExit(
            "error: %s is before the first issue (%s)" % (when.isoformat(), first.isoformat())
        )
    vol, start, first_no = chosen
    delta = (when - start).days
    return vol, first_no + delta, delta


def issue_by_published_list(when: date, path: str) -> tuple[int, int, int]:
    """Number by the list of published dates in `path` (one ISO date per line)."""
    dates = sorted(
        date.fromisoformat(line.strip())
        for line in open(path, encoding="utf-8")
        if line.strip() and not line.startswith("#")
    )
    if when not in dates:
        raise SystemExit("error: %s is not in %s" % (when.isoformat(), path))
    return 1, dates.index(when) + 1, dates.index(when)


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Print VOL./NO. for a given issue date (IST).")
    ap.add_argument("--date", help="issue date, YYYY-MM-DD (default: today in IST)")
    ap.add_argument("--json", action="store_true", help="machine-readable output")
    ap.add_argument("--from-file", help="number by this list of published dates instead")
    ap.add_argument("--verbose", action="store_true", help="explain the arithmetic")
    args = ap.parse_args(argv)

    when = date.fromisoformat(args.date) if args.date else ist_today()

    if args.from_file:
        vol, no, delta = issue_by_published_list(when, args.from_file)
    else:
        vol, no, delta = issue_for(when)

    if args.json:
        print(json.dumps({
            "date": when.isoformat(),
            "volume": vol,
            "number": no,
            "days_since_volume_start": delta,
            "dateline": "VOL. %d, NO. %d" % (vol, no),
        }))
    else:
        print("VOL. %d, NO. %d" % (vol, no))
        if args.verbose:
            print(
                "  issue date %s (IST) is %d day(s) after the first issue of volume %d"
                % (when.isoformat(), delta, vol),
                file=sys.stderr,
            )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
