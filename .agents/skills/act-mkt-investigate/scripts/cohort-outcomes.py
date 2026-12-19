import argparse
import csv
import json
import sys
from collections import defaultdict
from dataclasses import asdict, dataclass
from pathlib import Path


@dataclass
class GroupCounts:
    eligible: int = 0
    repeated_cohort_rows: int = 0
    event_rows: int = 0
    repeated_event_rows: int = 0
    matched: int = 0
    success_only: int = 0
    failure_only: int = 0
    conflicting: int = 0
    no_observation: int = 0


def rows(path, source, second_column):
    with path.open(encoding="utf-8-sig", newline="") as stream:
        reader = csv.reader(stream, strict=True)
        if next(reader, None) != ["unit", second_column]:
            raise ValueError(f"{source} needs the header unit,{second_column}")
        for row in reader:
            if len(row) != 2 or any(not value or value.strip() != value for value in row):
                raise ValueError(f"{source} row ending at line {reader.line_num} needs two nonempty, unpadded fields")
            yield reader.line_num, row[0], row[1]


def reconcile(cohort_path, events_path):
    assignments = {}
    groups = defaultdict(GroupCounts)
    for line, unit, group in rows(cohort_path, "cohort", "group"):
        if unit in assignments:
            if assignments[unit] != group:
                raise ValueError(f"cohort row ending at line {line} assigns a unit to multiple groups")
            groups[group].repeated_cohort_rows += 1
        else:
            assignments[unit] = group
            groups[group].eligible += 1

    observations = defaultdict(set)
    outside_units = set()
    outside_rows = 0
    for line, unit, outcome in rows(events_path, "events", "outcome"):
        if outcome not in {"success", "failure"}:
            raise ValueError(f"events row ending at line {line} needs outcome success or failure")
        if unit not in assignments:
            outside_units.add(unit)
            outside_rows += 1
            continue
        counts = groups[assignments[unit]]
        counts.event_rows += 1
        if outcome in observations[unit]:
            counts.repeated_event_rows += 1
        observations[unit].add(outcome)

    for unit, outcomes in observations.items():
        counts = groups[assignments[unit]]
        counts.matched += 1
        if len(outcomes) == 2:
            counts.conflicting += 1
        elif "success" in outcomes:
            counts.success_only += 1
        else:
            counts.failure_only += 1
    for counts in groups.values():
        counts.no_observation = counts.eligible - counts.matched
    return {
        "groups": {name: asdict(counts) for name, counts in groups.items()},
        "outside_cohort_event_rows": outside_rows,
        "outside_cohort_units": len(outside_units),
    }


def main():
    parser = argparse.ArgumentParser(description="Reconcile pre-windowed, unique eligible units with terminal observations.")
    parser.add_argument("--cohort", type=Path, required=True)
    parser.add_argument("--events", type=Path, required=True)
    args = parser.parse_args()
    try:
        result = reconcile(args.cohort, args.events)
    except (OSError, UnicodeError, csv.Error):
        parser.exit(2, "Could not read a valid UTF-8 CSV input.\n")
    except ValueError as error:
        parser.exit(2, f"{error}\n")
    json.dump(result, sys.stdout, sort_keys=True, indent=2)
    print()


if __name__ == "__main__":
    main()
