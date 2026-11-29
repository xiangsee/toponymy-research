#!/usr/bin/env python3
"""Reproduce the P1-L coverage and sample from the five county pages and second archive."""
from __future__ import annotations

import argparse
import csv
import re
from hashlib import sha256
from html import unescape
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FRAME_DATE = "2023-06-30"
SEED = f"P1-L-{FRAME_DATE}"
SAMPLE_PER_COUNTY = 8
XZQH = "https://www.xzqh.org/show/china/2023"
COUNTIES = {
    "PC": ("350722", "浦城县"),
    "JY": ("510185", "简阳市"),
    "WQ": ("130708", "万全区"),
    "PY": ("440113", "番禺区"),
    "NS": ("440115", "南沙区"),
}
EAST_CHENGDU = set(
    "石盘街道 养马街道 贾家街道 石板凳街道 三岔街道 草池街道 福田街道 "
    "玉成街道 丹景街道 芦葭镇 高明镇 武庙镇 壮溪镇 董家埂镇 海螺镇".split()
)
COMMITTEE_SUFFIX = re.compile(r"(村民委员会|村委会)$")


def read_county(path: Path, county: str) -> tuple[dict[str, str], dict[str, tuple[str, str]], str]:
    raw = path.read_bytes()
    page = raw.decode("gb18030")
    if "截至2023年6月末" not in page:
        raise ValueError(f"{path}: cutoff label differs")
    blocks = re.findall(r"<pre[^>]*>(.*?)</pre>", page, re.S | re.I)
    if len(blocks) != 1:
        raise ValueError(f"{path}: expected one list block")
    townships = {}
    villages = {}
    for raw_line in blocks[0].splitlines():
        line = unescape(re.sub(r"<[^>]*>", "", raw_line)).strip()
        if not line:
            continue
        if match := re.fullmatch(r"(\d{12})\s+(\d{3})\s+(.+)", line):
            code, classification, name = match.groups()
            if code in villages or code[:9] not in townships:
                raise ValueError(f"{path}: duplicate row or absent parent for {code}")
            villages[code] = (classification, name)
        elif match := re.fullmatch(r"(\d{9})000\s+(.+)", line):
            code, name = match.groups()
            if code != county + "000":
                if not code.startswith(county) or code in townships:
                    raise ValueError(f"{path}: invalid township {code}")
                townships[code] = name
        else:
            raise ValueError(f"{path}: unexpected row {line!r}")
    return townships, villages, sha256(raw).hexdigest()


def read_second_archive(path: Path) -> dict[str, dict[str, str]]:
    result: dict[str, dict[str, str]] = {code: {} for code, _ in COUNTIES.values()}
    with path.open(encoding="utf-8-sig", newline="") as handle:
        for row in csv.DictReader(handle):
            county = row["areaCode"]
            if county not in result:
                continue
            code = row["code"]
            if code in result[county] or row["streetCode"] != code[:9] or county != code[:6]:
                raise ValueError(f"{path}: duplicate code or inconsistent parent for {code}")
            result[county][code] = row["name"]
    return result


def calculate(input_dir: Path) -> tuple[list[dict[str, str]], list[dict[str, str]]]:
    second_archive = read_second_archive(input_dir / "modood-villages-2023.csv")
    coverage = []
    sample = []
    for region, (county, county_name) in COUNTIES.items():
        towns, rows, digest = read_county(input_dir / f"xz-{region}.html", county)
        second = second_archive[county]
        if rows.keys() != second.keys():
            raise ValueError(f"{county}: the archives differ on the set of village-level codes")
        source_url = f"{XZQH}/{county[:2]}/{county}.html"
        committees = {}
        community_count = 0
        for code, (classification, short_name) in rows.items():
            suffix = int(code[-3:])
            if 1 <= suffix <= 199:
                community_count += 1
            if not 200 <= suffix <= 399:
                continue
            witness = second[code]
            base = COMMITTEE_SUFFIX.sub("", witness)
            if short_name not in {witness, base, base + "村"}:
                raise ValueError(f"{county}: {code} names differ beyond the committee suffix")
            committees[code] = {
                "region": region,
                "county_code": county,
                "township": towns[code[:9]],
                "village_code": code,
                "urban_rural_code": classification,
                "short_name": short_name,
                "committee_label": witness,
                "draw_sha256": sha256(f"{SEED}|{code}".encode("ascii")).hexdigest(),
                "source_url": source_url,
            }
        if region == "JY" and len(set(towns.values()) & EAST_CHENGDU) != 15:
            raise ValueError("简阳: expected fifteen township names managed by Chengdu Eastern New Area")
        coverage.append({
            "region": region,
            "county_code": county,
            "county_name": county_name,
            "reference_date": FRAME_DATE,
            "role": "BOUNDARY_CONTROL" if region == "NS" else "TARGET",
            "township_rows": str(len(towns)),
            "all_village_level_rows": str(len(rows)),
            "committee_village_rows": str(len(committees)),
            "committee_community_rows": str(community_count),
            "other_rows": str(len(rows) - len(committees) - community_count),
            "committee_village_220_rows": str(
                sum(row["urban_rural_code"] == "220" for row in committees.values())
            ),
            "entrusted_village_rows": (
                str(sum(row["township"] in EAST_CHENGDU for row in committees.values()))
                if region == "JY" else ""
            ),
            "source_url": source_url,
            "source_sha256": digest,
        })
        if region != "NS":
            ranked = sorted(committees.values(), key=lambda row: (row["draw_sha256"], row["village_code"]))
            sample.extend({"draw_rank": str(rank), **row} for rank, row in enumerate(ranked[:SAMPLE_PER_COUNTY], 1))
    return coverage, sample


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input_dir", type=Path)
    args = parser.parse_args()
    coverage, sample = calculate(args.input_dir)
    for filename, calculated in (
        ("p1l_frame_coverage.csv", coverage), ("p1l_village_committee_sample.csv", sample),
    ):
        with (ROOT / "data" / filename).open(encoding="utf-8", newline="") as handle:
            if list(csv.DictReader(handle)) != calculated:
                raise SystemExit(f"{filename}: differs from the recalculated output")
    total = sum(int(row["committee_village_rows"]) for row in coverage if row["role"] == "TARGET")
    print(f"P1-L: {total} village committees in four counties and {len(sample)} reproducible sample rows.")


if __name__ == "__main__":
    main()
