#!/usr/bin/env python3
"""Extract unique user IDs from konpeito awards after applying filters.

Usage examples:

    python filter_konpeito_awards.py awards.json
    cat awards.json | python filter_konpeito_awards.py -

The script expects the input JSON to be a list of award objects matching the
schema shown in the prompt. It filters the data according to the rules below:

  * Only include items whose `award.type` is "konpeito".
  * Exclude items submitted by specific people.
  * Exclude items whose remark is "生图问题补偿".

It prints the list of unique user IDs that remain and, for each user ID, the
set of submitters associated with that user (after filtering).
"""

from __future__ import annotations

import argparse
import json
import sys
from collections import defaultdict
from pathlib import Path
from typing import DefaultDict, Iterable, List, Sequence, Set, Tuple


EXCLUDED_SUBMITTERS: Set[str] = {
    "IINUMA KANA",
    "房砚清",
    "赵明宇",
    "焦昱岐",
}

EXCLUDED_REMARKS: Set[str] = {"生图问题补偿"}


def load_input(source: str) -> Iterable[dict]:
    """Load JSON data from *source*.

    *source* can be a file path or ``-`` to read from stdin.
    """

    if source == "-":
        raw = sys.stdin.read()
    else:
        raw = Path(source).read_text(encoding="utf-8")

    try:
        data = json.loads(raw)
    except json.JSONDecodeError as exc:
        raise SystemExit(f"Failed to parse JSON: {exc}") from exc

    if not isinstance(data, Sequence):  # type: ignore[arg-type]
        raise SystemExit("Input JSON must be an array of award objects")

    return data  # type: ignore[return-value]


def filter_awards(records: Iterable[dict]) -> Tuple[Set[str], DefaultDict[str, Set[str]]]:
    """Filter records and return (unique_user_ids, user_id_to_submitters)."""

    unique_user_ids: Set[str] = set()
    user_id_to_submitters: DefaultDict[str, Set[str]] = defaultdict(set)

    for record in records:
        if not isinstance(record, dict):
            continue

        award = record.get("award") or {}
        if not isinstance(award, dict):
            continue

        if award.get("type") != "konpeito":
            continue

        submitter = record.get("submitter") or ""
        remark = record.get("remark")

        if submitter in EXCLUDED_SUBMITTERS:
            continue

        if remark in EXCLUDED_REMARKS:
            continue

        user_ids: List[str] = []
        raw_user_ids = record.get("userIds")
        if isinstance(raw_user_ids, list):
            user_ids = [str(user_id) for user_id in raw_user_ids if user_id]

        for user_id in user_ids:
            unique_user_ids.add(user_id)
            if submitter:
                user_id_to_submitters[user_id].add(submitter)

    return unique_user_ids, user_id_to_submitters


def print_report(unique_user_ids: Set[str], user_id_to_submitters: DefaultDict[str, Set[str]]) -> None:
    """Print the filtered results in a human-friendly way."""

    sorted_user_ids = sorted(unique_user_ids)

    print(f"Unique user IDs ({len(sorted_user_ids)}):")
    for user_id in sorted_user_ids:
        print(f"  - {user_id}")

    print("\nSubmitters per user ID:")
    for user_id in sorted_user_ids:
        submitters = sorted(user_id_to_submitters.get(user_id, set()))
        submitter_display = ", ".join(submitters) if submitters else "<unknown>"
        print(f"  - {user_id}: {submitter_display}")


def parse_args(argv: Sequence[str]) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "source",
        nargs="?",
        default="-",
        help="Path to JSON file or '-' to read from stdin (default: '-')",
    )
    return parser.parse_args(argv)


def main(argv: Sequence[str] | None = None) -> None:
    args = parse_args(argv or sys.argv[1:])
    records = load_input(args.source)
    unique_user_ids, user_id_to_submitters = filter_awards(records)
    print_report(unique_user_ids, user_id_to_submitters)


if __name__ == "__main__":
    main()
