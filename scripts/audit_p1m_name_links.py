#!/usr/bin/env python3
"""Recalculate the two archival comparisons for the fixed P1-L sample."""
from __future__ import annotations

import argparse
import csv
from collections import Counter, defaultdict
from pathlib import Path

from audit_p1l_village_frame import COMMITTEE_SUFFIX

ROOT = Path(__file__).resolve().parents[1]
EDITIONS = {"2018": "2018-10-31", "2020": "2020-06-30"}


def read_rows(path: Path):
    with path.open(encoding="utf-8-sig", newline="") as handle:
        yield from csv.DictReader(handle)


def read_villages(source: Path, year: str, counties: set[str]):
    towns = {
        row["code"]: row["name"] for row in read_rows(source / f"streets-{year}.csv")
        if row["areaCode"] in counties
    }
    villages = {}
    names = defaultdict(list)
    for row in read_rows(source / f"villages-{year}.csv"):
        county, code, name = row["areaCode"], row["code"], row["name"]
        if county not in counties or not 200 <= int(code[-3:]) <= 399:
            continue
        if code[:6] != county or code in villages or row["streetCode"] != code[:9] or code[:9] not in towns:
            raise ValueError(f"{year}: duplicate code or missing parent for {code}")
        villages[code] = name, towns[code[:9]]
        names[county, COMMITTEE_SUFFIX.sub("", name)].append(code)
    return villages, names


def calculate(source: Path) -> list[dict[str, str]]:
    anchors = list(read_rows(ROOT / "data/p1l_village_committee_sample.csv"))
    counties = {row["county_code"] for row in anchors}
    results = []
    for year, reference_date in EDITIONS.items():
        villages, names = read_villages(source, year, counties)
        for row in anchors:
            code, label, county = (row[key] for key in ("village_code", "committee_label", "county_code"))
            at_code_label, at_code_town = villages.get(code, ("", ""))
            candidates = sorted(names.get((county, COMMITTEE_SUFFIX.sub("", label)), []))
            if code in candidates:
                outcome = "SAME_CODE_NAME"
            elif len(candidates) == 1:
                outcome = "UNIQUE_NAME_OTHER_CODE"
            elif len(candidates) > 1:
                outcome = "MULTIPLE_NAME_CANDIDATES"
            elif at_code_label:
                outcome = "SAME_CODE_OTHER_NAME"
            else:
                outcome = "NO_CANDIDATE"
            results.append({
                "older_reference_date": reference_date,
                "region": row["region"],
                "draw_rank": row["draw_rank"],
                "village_code_2023": code,
                "township_2023": row["township"],
                "short_name_2023": row["short_name"],
                "committee_label_2023": label,
                "outcome": outcome,
                "older_label_at_same_code": at_code_label,
                "older_town_at_same_code": at_code_town,
                "older_name_candidates": "|".join(candidates),
                "older_candidate_labels": "|".join(villages[c][0] for c in candidates),
                "older_candidate_towns": "|".join(villages[c][1] for c in candidates),
            })
    return results


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source_dir", type=Path)
    args = parser.parse_args()
    calculated = calculate(args.source_dir)
    saved = list(read_rows(ROOT / "data/p1m_committee_matches.csv"))
    if saved != calculated:
        raise SystemExit("p1m_committee_matches.csv differs from the archival recalculation")
    for date in EDITIONS.values():
        counts = Counter(row["outcome"] for row in calculated if row["older_reference_date"] == date)
        print(date, dict(sorted(counts.items())))


if __name__ == "__main__":
    main()
