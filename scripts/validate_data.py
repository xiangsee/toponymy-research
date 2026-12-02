#!/usr/bin/env python3
"""Validate reference integrity, IDs and syntax of public research registers.

This checks bookkeeping only: it CANNOT determine if historical claims are true.
"""
from __future__ import annotations

import csv
import json
import re
from collections import Counter
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def rows_from(relative: str):
    with (ROOT / relative).open(encoding="utf-8-sig", newline="") as handle:
        return list(csv.DictReader(handle))


def required_unique(rows, id_col: str, label: str):
    seen = set()
    for line, item in enumerate(rows, 2):
        value = (item.get(id_col) or "").strip()
        if not value or value in seen:
            raise ValueError(f"{label} at line {line}: duplicate/missing {id_col}: {value!r}")
        seen.add(value)
    return seen


def source_refs(refs: str, known: set[str], label: str, line: int):
    for ref in (refs or "").split("|"):
        if ref.strip() and ref.strip() not in known:
            raise ValueError(f"{label} line {line}: unknown source {ref!r}")


def validate_p1j():
    regions = {"PC", "JY", "WQ", "PY"}
    readable = {"SITE_READ", "SECTION_READ", "EXCERPT_READ", "FULL_TEXT_READ"}
    files = {
        "sources": ("source_id", rows_from("data/p1j_sources.csv")),
        "settlements": ("settlement_id", rows_from("data/p1j_settlements.csv")),
        "evidence": ("evidence_id", rows_from("data/p1j_settlement_evidence.csv")),
    }
    for label, (id_column, rows) in files.items():
        required_unique(rows, id_column, f"P1-J {label}")
        if not rows or any(None in row or None in row.values() for row in rows):
            raise ValueError(f"P1-J {label}: empty table or wrong field count")

    sources = {row["source_id"]: row for row in files["sources"][1]}
    sites = {row["settlement_id"]: row for row in files["settlements"][1]}
    evidence = files["evidence"][1]
    for source_id, source in sources.items():
        if source["region"] not in regions | {"ALL"} or not source["url"].startswith("https://"):
            raise ValueError(f"{source_id}: invalid region or source URL")
        if source["review_state"] not in {"READ", "REFERENCE", "SUSPENDED"}:
            raise ValueError(f"{source_id}: invalid source review state")
        for field in ("title", "creator", "edition", "source_family", "source_role",
                      "access_status", "reuse_status", "source_locator"):
            if not source[field].strip():
                raise ValueError(f"{source_id}: missing {field}")
        date.fromisoformat(source["checked_on"])

    allowed_frames = {
        "PHYSICAL_SETTLEMENT": {"FRAME_UNVERIFIED", "FRAME_VERIFIED"},
        "ADMIN_VILLAGE_PROXY": {"UNIT_UNRESOLVED"},
    }
    site_keys = set()
    for site_id, site in sites.items():
        key = (site["region"], site["entity_type"], site["name"], site["place_as_observed"])
        if key in site_keys or site["region"] not in regions:
            raise ValueError(f"{site_id}: duplicate settlement key or invalid region")
        site_keys.add(key)
        if site["frame_status"] not in allowed_frames.get(site["entity_type"], set()):
            raise ValueError(f"{site_id}: inconsistent unit and frame status")
        for field in ("name", "place_as_observed", "place_reference_time", "selection_group", "scope_note"):
            if not site[field].strip():
                raise ValueError(f"{site_id}: missing {field}")

    levels = {
        "DIRECTLY_READ": {"HIGH", "MEDIUM"},
        "RETROSPECTIVE": {"MEDIUM", "LOW"},
        "TRADITION": {"LOW"},
        "UNEXPLAINED": {"UNASSESSED"},
        "DATE_CONFLICT": {"UNASSESSED"},
    }
    kinds = {"NAME_ATTESTATION", "HISTORICAL_USE", "ETYMOLOGY", "NAME_RELATION", "DATE_CONFLICT"}
    attested = set()
    explained_or_unknown = set()
    target_attested = set()
    evidence_keys = set()
    for row in evidence:
        label = row["evidence_id"]
        site = sites.get(row["settlement_id"])
        source = sources.get(row["source_id"])
        if site is None or source is None:
            raise ValueError(f"{label}: unknown settlement or source")
        if (source["region"] not in {site["region"], "ALL"}
                or source["access_status"] not in readable or source["review_state"] != "READ"):
            raise ValueError(f"{label}: record requires accessible text for the correct region")
        for field in ("locator", "entity_scope", "name_form", "statement", "limitation"):
            if not row[field].strip():
                raise ValueError(f"{label}: missing {field}")
        key = tuple(value for field, value in row.items() if field != "evidence_id")
        if key in evidence_keys:
            raise ValueError(f"{label}: duplicate evidence")
        evidence_keys.add(key)
        kind, status, basis = (row[field] for field in ("claim_kind", "claim_status", "time_basis"))
        if kind not in kinds or (status == "UNEXPLAINED" and kind != "ETYMOLOGY"):
            raise ValueError(f"{label}: invalid claim kind for this status")
        if row["confidence"] not in levels.get(status, set()):
            raise ValueError(f"{label}: confidence is inconsistent with evidence status")
        if basis not in {"SOURCE_CONTEXT", "REPORTED_PERIOD", "UNKNOWN", "CONFLICT"} or (
            (basis == "UNKNOWN") != (not row["event_time"].strip())
        ):
            raise ValueError(f"{label}: time and time basis are inconsistent")
        conflict = kind == "DATE_CONFLICT"
        if conflict != (status == "DATE_CONFLICT") or conflict != (basis == "CONFLICT"):
            raise ValueError(f"{label}: conflicting dates must remain flagged")
        if (kind == "NAME_RELATION") != bool(row["related_name"].strip()):
            raise ValueError(f"{label}: a name relation requires both names")
        site_id = row["settlement_id"]
        if kind == "NAME_ATTESTATION" and status == "DIRECTLY_READ" and row["name_form"] == site["name"]:
            attested.add(site_id)
            if source["source_role"] == "TARGET_EDITION" and row["entity_scope"] == "SETTLEMENT":
                target_attested.add(site_id)
        if kind == "ETYMOLOGY" and row["entity_scope"] in {"SETTLEMENT", "ADMIN_VILLAGE"}:
            explained_or_unknown.add(site_id)

    if sites.keys() - (attested & explained_or_unknown):
        raise ValueError("P1-J: each site needs a documented name and an etymology assessment")
    verified = {sid for sid, site in sites.items() if site["frame_status"] == "FRAME_VERIFIED"}
    if verified - target_attested:
        raise ValueError("P1-J: a confirmed baseline requires a readable target record for the settlement")

    counts = Counter(site["region"] for site in sites.values())
    print(f"P1-J: {len(sites)} settlements/candidates ({dict(sorted(counts.items()))}), "
          f"{len(evidence)} evidence rows, {len(sources)} sources, {len(verified)} verified baseline entries")


def validate_p1k():
    coverage = rows_from("data/p1k_batch_coverage.csv")
    entries = rows_from("data/p1k_register_entries.csv")
    evidence = rows_from("data/p1k_name_evidence.csv")
    for label, key, rows in (
        ("coverage", "batch", coverage),
        ("entries", "record_id", entries),
        ("evidence", "evidence_id", evidence),
    ):
        if not rows or any(None in row or None in row.values() for row in rows):
            raise ValueError(f"P1-K {label}: empty table or wrong field count")
        required_unique(rows, key, f"P1-K {label}")

    batches = {row["batch"]: row for row in coverage}
    if set(batches) != {"1", "2", "3", "4", "5", "6"}:
        raise ValueError("P1-K: expected six official editions")
    sites = {row["settlement_id"]: row["region"] for row in rows_from("data/p1j_settlements.csv")}
    regions = {"PC": "福建省", "JY": "四川省", "WQ": "河北省", "PY": "广东省"}
    provinces = {"福建省": "fujian", "四川省": "sichuan", "河北省": "hebei", "广东省": "guangdong"}
    positions = set()
    target_counts = Counter()
    for row in entries:
        record = row["record_id"]
        batch, region, province = (row[key] for key in ("batch", "region", "province"))
        position = int(row["province_position"])
        location = (batch, province, position)
        if batch not in batches or position <= 0 or location in positions:
            raise ValueError(f"{record}: invalid or duplicate place in the published list")
        positions.add(location)
        if province in provinces and position > int(batches[batch][f"{provinces[province]}_rows_read"]):
            raise ValueError(f"{record}: row lies outside the province's list")
        if row["role"] == "TARGET" and regions.get(region) == province:
            target_counts[batch, region] += 1
        elif row["role"] != "CONTROL" or region != "OUTSIDE":
            raise ValueError(f"{record}: inconsistent region and role")
        site = row["p1j_settlement_id"]
        if site and sites.get(site) != region:
            raise ValueError(f"{record}: unknown or out-of-region P1-J settlement")
        if not row["source_url"].startswith("https://") or not all(
            row[field] for field in ("name_as_listed", "settlement_name", "source_locator", "link_note")
        ):
            raise ValueError(f"{record}: missing name or provenance")

    for batch, row in batches.items():
        date.fromisoformat(row["edition_month"] + "-01")
        date.fromisoformat(row["checked_on"])
        if (not row["list_url"].startswith("https://")
                or not re.fullmatch(r"[0-9a-f]{64}", row["input_sha256"])):
            raise ValueError(f"P1-K batch {batch}: invalid input provenance")
        province_total = sum(int(row[f"{province}_rows_read"]) for province in provinces.values())
        if province_total > int(row["national_rows_read"]):
            raise ValueError(f"P1-K batch {batch}: province totals exceed the national total")
        for region in regions:
            if int(row[f"{region.lower()}_hits"]) != target_counts[batch, region]:
                raise ValueError(f"P1-K batch {batch}: published row count mismatch for {region}")

    record_ids = {row["record_id"] for row in entries}
    for row in evidence:
        if (row["record_id"] not in record_ids or not row["source_url"].startswith("https://")
                or row["confidence"] not in {"HIGH", "MEDIUM", "LOW"}
                or not all(value.strip() for value in row.values())):
            raise ValueError(f"{row['evidence_id']}: missing reference or evidence fields")
    print(f"P1-K: {len(batches)} batches, {sum(target_counts.values())} target entries, "
          f"{len(entries) - sum(target_counts.values())} comparison entries, {len(evidence)} evidence rows")


def validate_p1l():
    coverage = rows_from("data/p1l_frame_coverage.csv")
    sample = rows_from("data/p1l_village_committee_sample.csv")
    points = rows_from("data/p1l_resident_point_checks.csv")
    for label, key, rows in (
        ("coverage", "region", coverage),
        ("committee sample", "village_code", sample),
        ("resident point checks", "place_code", points),
    ):
        if not rows or any(None in row or None in row.values() for row in rows):
            raise ValueError(f"P1-L {label}: empty table or wrong field count")
        required_unique(rows, key, f"P1-L {label}")
    regions = {row["region"]: row for row in coverage}
    targets = {"PC", "JY", "WQ", "PY"}
    if set(regions) != targets | {"NS"}:
        raise ValueError("P1-L: missing target region or geographic control")
    for region, row in regions.items():
        role = "TARGET" if region in targets else "BOUNDARY_CONTROL"
        villages = int(row["committee_village_rows"])
        others = int(row["committee_community_rows"]) + int(row["other_rows"])
        if (row["role"] != role or row["reference_date"] != "2023-06-30"
                or villages + others != int(row["all_village_level_rows"])
                or not 0 <= int(row["committee_village_220_rows"]) <= villages
                or not re.fullmatch(r"[0-9a-f]{64}", row["source_sha256"])):
            raise ValueError(f"P1-L {region}: inconsistent coverage")

    sample_counts = Counter()
    for row in sample:
        region, code = row["region"], row["village_code"]
        sample_counts[region] += 1
        if (region not in targets or row["county_code"] != regions[region]["county_code"]
                or not re.fullmatch(r"\d{12}", code) or not code.startswith(row["county_code"])
                or not 200 <= int(code[-3:]) <= 399
                or int(row["draw_rank"]) != sample_counts[region]
                or row["source_url"] != regions[region]["source_url"]
                or not re.fullmatch(r"[0-9a-f]{64}", row["draw_sha256"])):
            raise ValueError(f"P1-L {code}: sample requires a village committee with a reproducible locator")

    point_counts = Counter()
    required_unique(points, "evidence_id", "P1-L resident point evidence")
    for row in points:
        if (row["query_edition"] != "2018" or row["place_type_code"] != "22200"
                or row["place_type"] != "农村居民点"
                or not row["place_code"].startswith(row["source_county_code"])
                or not row["query_url"].startswith("https://dmfw.mca.gov.cn/9095/stname/listPub?")
                or not re.fullmatch(r"[0-9a-f]{64}", row["response_sha256"])
                or row["initial_read"] != "SUCCESS"
                or any(row[field] not in {"MATCH", "HTTP_500"} for field in
                       ("repeat_query", "second_repeat_query"))):
            raise ValueError(f"{row['evidence_id']}: expected a directly located rural resident point")
        if row["role"] == "TARGET":
            point_counts[row["region"]] += 1
        elif row["role"] != "OUTSIDE_CONTROL":
            raise ValueError(f"{row['evidence_id']}: invalid point role")
    if sample_counts != {region: 8 for region in targets} or point_counts != {region: 2 for region in targets}:
        raise ValueError("P1-L: inconsistent counts for the two samples")
    print(f"P1-L: {len(sample)} committee sample rows, {sum(point_counts.values())} rural resident point checks")


def validate_p1m():
    comparisons = rows_from("data/p1m_committee_matches.csv")
    gazette = rows_from("data/p1m_pucheng_gazette_witnesses.csv")
    links = rows_from("data/p1m_resident_committee_links.csv")
    for label, rows in (("comparisons", comparisons), ("gazette", gazette), ("links", links)):
        if not rows or any(None in row or None in row.values() for row in rows):
            raise ValueError(f"P1-M {label}: empty table or wrong field count")

    sample = {row["village_code"]: row for row in rows_from("data/p1l_village_committee_sample.csv")}
    dates = {"2018-10-31", "2020-06-30"}
    seen = set()
    for row in comparisons:
        code, date = row["village_code_2023"], row["older_reference_date"]
        source = sample.get(code)
        if (date not in dates or (code, date) in seen or source is None
                or any(row[key] != source[key] for key in ("region", "draw_rank"))
                or any(row[f"{key}_2023"] != source[key] for key in ("township", "short_name", "committee_label"))):
            raise ValueError(f"P1-M {code} {date}: invalid or duplicate sample reference")
        seen.add((code, date))
        candidates, labels, towns = (
            row[field].split("|") if row[field] else []
            for field in ("older_name_candidates", "older_candidate_labels", "older_candidate_towns")
        )
        if (len(candidates) != len(labels) or len(candidates) != len(towns)
                or candidates != sorted(set(candidates))
                or any(not re.fullmatch(r"\d{12}", c) or not c.startswith(code[:6]) for c in candidates)):
            raise ValueError(f"P1-M {code} {date}: inconsistent old name candidates")
        at_code = bool(row["older_label_at_same_code"])
        conditions = {
            "SAME_CODE_NAME": at_code and code in candidates,
            "UNIQUE_NAME_OTHER_CODE": len(candidates) == 1 and code not in candidates,
            "MULTIPLE_NAME_CANDIDATES": len(candidates) > 1 and code not in candidates,
            "SAME_CODE_OTHER_NAME": at_code and not candidates,
            "NO_CANDIDATE": not at_code and not candidates,
        }
        if not conditions.get(row["outcome"]) or at_code != bool(row["older_town_at_same_code"]):
            raise ValueError(f"P1-M {code} {date}: inconsistent comparison outcome")
    if seen != {(code, date) for code in sample for date in dates}:
        raise ValueError("P1-M: each current sample needs both earlier comparisons")

    required_unique(gazette, "witness_id", "P1-M gazette witness")
    gazette_codes = required_unique(gazette, "village_code_2023", "P1-M gazette sample")
    if gazette_codes != {code for code, row in sample.items() if row["region"] == "PC"}:
        raise ValueError("P1-M: each Pucheng sample needs a gazette reference")
    for row in gazette:
        if (row["anchor_name_2023"] != sample[row["village_code_2023"]]["short_name"]
                or int(row["natural_village_count_as_listed"]) <= 0
                or not row["source_url"].startswith("https://") or not row["source_locator"]):
            raise ValueError(f"{row['witness_id']}: incomplete gazette reference")

    point_source = {row["evidence_id"]: row for row in rows_from("data/p1l_resident_point_checks.csv")
                    if row["role"] == "TARGET"}
    required_unique(links, "link_id", "P1-M resident point link")
    if required_unique(links, "p1l_evidence_id", "P1-M resident point reference") != point_source.keys():
        raise ValueError("P1-M: each target rural resident point needs a committee check")
    for row in links:
        point = point_source[row["p1l_evidence_id"]]
        absent = row["evidence_basis"] == "NO_EXACT_COMMITTEE_NAME"
        codes = [row[f"committee_code_{year}"] for year in (2018, 2020, 2023)]
        if (row["region"] != point["region"] or row["resident_place_code"] != point["place_code"]
                or row["resident_name_2018_edition"] != point["name_as_returned"]
                or (any(codes) if absent else any(not re.fullmatch(r"\d{12}", c) for c in codes))
                or not row["source_url"].startswith("https://") or not row["source_locator"]):
            raise ValueError(f"{row['link_id']}: incomplete resident-point provenance")
    print(f"P1-M: {len(comparisons)} archival comparisons, {len(gazette)} gazette witnesses, "
          f"{len(links)} resident-point links")


def validate_p1n():
    coverage = rows_from("data/p1n_map_coverage.csv")
    nodes = rows_from("data/p1n_map_rural_nodes.csv")
    checks = rows_from("data/p1n_resident_point_checks.csv")
    for label, key, rows in (("coverage", "region", coverage), ("nodes", "osm_node_id", nodes),
                             ("checks", "p1l_evidence_id", checks)):
        if not rows or any(None in row or None in row.values() for row in rows):
            raise ValueError(f"P1-N {label}: empty table or wrong field count")
        required_unique(rows, key, f"P1-N {label}")

    statistical_codes = {row["region"]: row["county_code"] for row in rows_from("data/p1l_frame_coverage.csv")
                         if row["role"] == "TARGET"}
    snapshot = "2023-06-30T23:59:59Z"
    counts = Counter((node["region"], node["place_tag"]) for node in nodes)
    if {row["region"] for row in coverage} != statistical_codes.keys():
        raise ValueError("P1-N: expected the four target regions")
    for row in coverage:
        region = row["region"]
        if (row["snapshot_utc"] != snapshot or row["statistical_county_code"] != statistical_codes[region]
                or not 0 <= int(row["inside_named_place_nodes"]) <= int(row["inside_place_nodes"])
                <= int(row["bbox_place_nodes"])
                or any(not 0 <= counts[region, tag] == int(row[f"named_{tag}_nodes"]) <= int(row[f"{tag}_nodes"])
                       for tag in ("village", "hamlet"))
                or any(not re.fullmatch(r"[0-9a-f]{64}", row[field])
                       for field in ("boundary_elements_sha256", "node_elements_sha256"))):
            raise ValueError(f"P1-N {region}: inconsistent snapshot or node counts")

    for node in nodes:
        if (node["region"] not in statistical_codes or node["snapshot_utc"] != snapshot
                or node["place_tag"] not in {"village", "hamlet"} or not node["osm_node_id"].isdigit()
                or not any(node[key] for key in ("name", "name_zh", "name_zh_hans"))):
            raise ValueError(f"P1-N {node['osm_node_id']}: invalid named map node")

    controls = {row["evidence_id"]: row for row in rows_from("data/p1l_resident_point_checks.csv")
                if row["role"] == "TARGET"}
    if {row["p1l_evidence_id"] for row in checks} != controls.keys():
        raise ValueError("P1-N: expected one map check per P1-L control")
    for row in checks:
        control = controls[row["p1l_evidence_id"]]
        expected_ids = {node["osm_node_id"] for node in nodes if node["region"] == row["region"]
                        and row["gazette_name"] in (node["name"], node["name_zh"], node["name_zh_hans"])}
        exact_rural = set(filter(None, row["exact_village_hamlet_nodes"].split("|")))
        if ((row["region"], row["gazette_edition"], row["gazette_place_code"], row["gazette_name"])
                != (control["region"], control["query_edition"], control["place_code"], control["name_as_returned"])
                or {ref.split(":", 1)[0] for ref in exact_rural} != expected_ids
                or not exact_rural.issubset(row["exact_place_nodes"].split("|"))):
            raise ValueError(f"P1-N {row['p1l_evidence_id']}: inconsistent control or name match")
    print(f"P1-N: {len(nodes)} named map nodes, {len(checks)} resident-point checks")


def validate():
    cases = rows_from("data/seed_cases.csv")
    sources = rows_from("data/source_registry.csv")
    claims = rows_from("data/p1a_claim_register.csv")
    witnesses = rows_from("data/p1a_inscription_register.csv")
    attestations = rows_from("data/p1a_name_attestations.csv")
    qin_han_events = rows_from("data/p1b_qin_han_name_events.csv")
    lifecycle_events = rows_from("data/p1b_lifecycle_events.csv")
    qiao_transfers = rows_from("data/p1c_qiao_name_transfers.csv")
    sui_tang_events = rows_from("data/p1d_sui_tang_name_events.csv")
    song_yuan_events = rows_from("data/p1d_song_yuan_urban_name_events.csv")
    industry_port_events = rows_from("data/p1d_industry_port_name_events.csv")
    reign_events = rows_from("data/p1d_song_reign_name_events.csv")
    reign_disputes = rows_from("data/p1d_reign_naming_disputes.csv")
    jiading_witnesses = rows_from("data/p1d_jiading_evidence_witnesses.csv")
    p1d_claim_updates = rows_from("data/p1d_claim_lifecycle_updates.csv")
    name_referents = rows_from("data/p1b_name_referents.csv")
    referent_relations = rows_from("data/p1b_name_referent_relations.csv")
    catalog_queries = rows_from("data/p1a_catalog_queries.csv")
    relations = rows_from("data/p1a_historical_name_relations.csv")
    if not all((cases, sources, claims, witnesses, attestations,
                catalog_queries, relations, qin_han_events,
                name_referents, referent_relations, lifecycle_events, qiao_transfers,
                sui_tang_events, song_yuan_events, industry_port_events,
                p1d_claim_updates, reign_events, reign_disputes,
                jiading_witnesses)):
        raise ValueError("Research registers cannot be empty")

    case_ids = required_unique(cases, "case_id", "case")
    source_ids = required_unique(sources, "source_id", "source")
    claim_ids = required_unique(claims, "claim_id", "claim")
    witness_ids = required_unique(witnesses, "object_id", "inscription witness")
    attestation_ids = required_unique(attestations, "attestation_id", "name attestation")
    query_ids = required_unique(catalog_queries, "query_id", "catalog query")
    relation_ids = required_unique(relations, "relation_id", "name relation")
    event_ids = required_unique(qin_han_events, "event_id", "Qin-Han event")
    lifecycle_event_ids = required_unique(lifecycle_events, "event_id", "lifecycle event")
    qiao_transfer_ids = required_unique(qiao_transfers, "record_id", "qiao transfer")
    sui_tang_event_ids = required_unique(sui_tang_events, "event_id", "Sui-Tang event")
    song_yuan_event_ids = required_unique(song_yuan_events, "event_id", "Song-Yuan urban name event")
    industry_port_event_ids = required_unique(industry_port_events, "event_id", "industry-port naming event")
    reign_event_ids = required_unique(reign_events, "event_id", "reign-name event")
    reign_dispute_ids = required_unique(reign_disputes, "dispute_id", "reign-name dispute")
    jiading_witness_ids = required_unique(jiading_witnesses, "witness_id", "Jiading source witness")
    p1d_claim_update_ids = required_unique(p1d_claim_updates, "update_id", "P1-D claim lifecycle update")
    referent_ids = required_unique(name_referents, "referent_id", "name referent")
    ref_relation_ids = required_unique(referent_relations, "relation_id", "referent relation")
    for line, case in enumerate(cases, 2):
        if not (case.get("name_zh") or "").strip():
            raise ValueError(f"Missing name at line {line}")
        if case.get("claim_status") not in {
            "QUESTION_ONLY", "IN_RESEARCH", "NEEDS_REVIEW", "CHECKED", "DISPUTED"
        }:
            raise ValueError(f"Unexpected case status at line {line}")
    for line, source in enumerate(sources, 2):
        url = source.get("url") or ""
        if url and not url.startswith("https://"):
            raise ValueError(f"Untrusted URL format at line {line}")

    for line, claim in enumerate(claims, 2):
        source_refs(claim.get("source_ids", ""), source_ids, "claim", line)
        if not (claim.get("not_established") or "").strip():
            raise ValueError(f"Missing claim limitations at line {line}")
    for line, witness in enumerate(witnesses, 2):
        source_refs(witness.get("source_ids", ""), source_ids, "witness", line)
        if not (witness.get("verification_next") or "").strip():
            raise ValueError(f"Missing witness verification_next at line {line}")

    for line, attestation in enumerate(attestations, 2):
        case_id = (attestation.get("case_id") or "").strip()
        if case_id not in case_ids:
            raise ValueError(f"attestation line {line}: unknown case {case_id!r}")
        source_refs(attestation.get("source_ids", ""), source_ids, "attestation", line)
        for field in ("catalog_identifier", "role_hypothesis", "source_review_level",
                      "not_established", "verification_next"):
            if not (attestation.get(field) or "").strip():
                raise ValueError(f"attestation line {line}: missing {field}")

    for line, query in enumerate(catalog_queries, 2):
        if query.get("case_id") not in case_ids:
            raise ValueError(f"catalog query line {line}: unknown case {query.get('case_id')!r}")
        source_refs(query.get("source_ids", ""), source_ids, "catalog query", line)
        if not (query.get("normalized_search_number") or "").strip():
            raise ValueError(f"catalog query line {line}: missing search number")
        if query.get("lookup_status") == "QUERY_PLANNED" and (
            query.get("object_identity_status") not in ("SAME_OBJECT_UNKNOWN", "UNVERIFIED")
        ):
            raise ValueError(f"catalog query line {line}: cannot confirm object identity before lookup")
    for line, relation in enumerate(relations, 2):
        for field in ("from_attestation_id", "to_attestation_id"):
            if relation.get(field) not in attestation_ids:
                raise ValueError(f"name relation line {line}: unknown {field}={relation.get(field)!r}")
        source_refs(relation.get("source_ids", ""), source_ids, "name relation", line)
        for field in ("epistemic_status", "evidence_gap", "invalid_inference", "verification_next"):
            if not (relation.get(field) or "").strip():
                raise ValueError(f"name relation line {line}: missing {field}")

    for line, event in enumerate(qin_han_events, 2):
        if event.get("case_id") not in case_ids:
            raise ValueError(f"Qin-Han event line {line}: unknown case {event.get('case_id')!r}")
        source_refs(event.get("source_ids", ""), source_ids, "Qin-Han event", line)
        for field in ("event_type", "time_scope", "time_basis", "evidence_status",
                      "not_established", "verification_next"):
            if not (event.get(field) or "").strip():
                raise ValueError(f"Qin-Han event line {line}: missing {field}")

    for line, referent in enumerate(name_referents, 2):
        if referent.get("case_id") not in case_ids:
            raise ValueError(f"name referent line {line}: unknown case {referent.get('case_id')!r}")
        source_refs(referent.get("source_ids", ""), source_ids, "name referent", line)
        for field in ("name_or_form", "referent_type", "time_scope", "assertion_status", "not_established"):
            if not (referent.get(field) or "").strip():
                raise ValueError(f"name referent line {line}: missing {field}")
    for line, relation in enumerate(referent_relations, 2):
        for field in ("from_referent_id", "to_referent_id"):
            if relation.get(field) not in referent_ids:
                raise ValueError(f"referent relation line {line}: unknown {field}={relation.get(field)!r}")
        source_refs(relation.get("source_ids", ""), source_ids, "referent relation", line)
        for field in ("relation_type", "proof_level", "supported_claim", "not_established", "verification_next"):
            if not (relation.get(field) or "").strip():
                raise ValueError(f"referent relation line {line}: missing {field}")

    for line, event in enumerate(lifecycle_events, 2):
        if event.get("case_id") not in case_ids:
            raise ValueError(f"lifecycle event line {line}: unknown case {event.get('case_id')!r}")
        if event.get("referent_id") not in referent_ids:
            raise ValueError(f"lifecycle event line {line}: unknown referent {event.get('referent_id')!r}")
        source_refs(event.get("source_ids", ""), source_ids, "lifecycle event", line)
        for field in ("name_form", "use_channel", "event_type", "time_scope",
                      "time_certainty", "evidence_status", "not_established", "verification_next"):
            if not (event.get(field) or "").strip():
                raise ValueError(f"lifecycle event line {line}: missing {field}")
        if event.get("time_certainty") == "EXACT_GOV_ORDER_DATE" and not (
            "GOV" in event.get("evidence_status", "")
        ):
            raise ValueError(f"lifecycle event line {line}: exact government date requires government evidence status")

    for line, transfer in enumerate(qiao_transfers, 2):
        if transfer.get("case_id") not in case_ids:
            raise ValueError(f"qiao transfer line {line}: unknown case {transfer.get('case_id')!r}")
        source_refs(transfer.get("source_ids", ""), source_ids, "qiao transfer", line)
        for field in ("original_name", "qiao_name", "event_type", "source_status",
                      "unknowns", "next_verification"):
            if not (transfer.get(field) or "").strip():
                raise ValueError(f"qiao transfer line {line}: missing {field}")

    for line, event in enumerate(sui_tang_events, 2):
        if event.get("case_id") not in case_ids:
            raise ValueError(f"Sui-Tang event line {line}: unknown case {event.get('case_id')!r}")
        source_refs(event.get("source_ids", ""), source_ids, "Sui-Tang event", line)
        for field in ("name_form", "admin_generic", "date_or_range", "event_type",
                      "source_status", "not_established", "verification_next"):
            if not (event.get(field) or "").strip():
                raise ValueError(f"Sui-Tang event line {line}: missing {field}")

    for line, event in enumerate(song_yuan_events, 2):
        if event.get("case_id") not in case_ids:
            raise ValueError(f"Song-Yuan event line {line}: unknown case {event.get('case_id')!r}")
        source_refs(event.get("source_ids", ""), source_ids, "Song-Yuan event", line)
        for field in ("name_form", "historical_object_type", "time_scope", "time_basis",
                      "event_type", "evidence_status", "supported_statement",
                      "not_established", "verification_next"):
            if not (event.get(field) or "").strip():
                raise ValueError(f"Song-Yuan event line {line}: missing {field}")
        if event.get("evidence_status") == "CLASSICAL_CHRONICLE_AND_GOV_CALENDAR" and not (
            event.get("source_ids") or ""
        ):
            raise ValueError(f"Song-Yuan event line {line}: chronology cannot have missing source IDs")

    for line, event in enumerate(industry_port_events, 2):
        if event.get("case_id") not in case_ids:
            raise ValueError(f"industry-port naming event line {line}: unknown case {event.get('case_id')!r}")
        source_refs(event.get("source_ids", ""), source_ids, "industry-port naming event", line)
        for field in ("name_form", "historical_object_type", "time_scope", "time_basis",
                      "event_type", "evidence_status", "supported_statement",
                      "not_established", "verification_next"):
            if not (event.get(field) or "").strip():
                raise ValueError(f"industry-port naming event line {line}: missing {field}")
        if event.get("event_type") == "LATER_ETYMOLOGY_BOTTOM_MARK_CLAIM" and (
            "DISPUTED" not in event.get("evidence_status", "")
        ):
            raise ValueError(f"industry-port event line {line}: bottom-mark etymology must retain disputed status")

    for line, change in enumerate(p1d_claim_updates, 2):
        source_refs(change.get("source_ids", ""), source_ids, "P1-D claim lifecycle", line)
        for field in ("affected_claim", "impact_type", "current_status",
                      "previous_assumption", "new_evidence",
                      "evidence_limit", "verification_next"):
            if not (change.get(field) or "").strip():
                raise ValueError(f"P1-D lifecycle line {line}: missing {field}")

    for line, event in enumerate(reign_events, 2):
        if event.get("case_id") not in case_ids:
            raise ValueError(f"reign event line {line}: unknown case {event.get('case_id')!r}")
        source_refs(event.get("source_ids", ""), source_ids, "reign event", line)
        for field in ("name_form", "historical_object_type", "historical_date", "date_basis",
                      "event_type", "naming_basis", "administrative_reason",
                      "evidence_status", "not_established", "verification_next"):
            if not (event.get(field) or "").strip():
                raise ValueError(f"reign event line {line}: missing {field}")
        if event.get("event_type") == "CHRONOLOGICAL_NEGATIVE_CONTROL" and (
            "TEMPORAL_NEGATIVE" not in event.get("evidence_status", "")
        ):
            raise ValueError(f"reign event line {line}: early same-form name cannot be an unqualified reign-derived toponym")
    for line, dispute in enumerate(reign_disputes, 2):
        if dispute.get("case_id") not in case_ids:
            raise ValueError(f"reign dispute line {line}: unknown case {dispute.get('case_id')!r}")
        source_refs(dispute.get("source_a_ids", ""), source_ids, "reign dispute version A", line)
        source_refs(dispute.get("source_b_ids", ""), source_ids, "reign dispute version B", line)
        for field in ("issue_type", "version_a", "version_b", "current_status",
                      "why_not_resolved", "verification_next"):
            if not (dispute.get(field) or "").strip():
                raise ValueError(f"reign dispute line {line}: missing {field}")

    for line, witness in enumerate(jiading_witnesses, 2):
        if witness.get("case_id") not in case_ids:
            raise ValueError(f"Jiading witness line {line}: unknown case {witness.get('case_id')!r}")
        source_refs(witness.get("source_ids", ""), source_ids, "Jiading witness", line)
        for field in ("author_or_record", "evidence_content_date", "record_written_or_compiled",
                      "event_or_text_type", "specific_attestation", "provenance_family",
                      "source_review_level", "research_inference", "not_established",
                      "verification_next"):
            if not (witness.get(field) or "").strip():
                raise ValueError(f"Jiading witness line {line}: missing {field}")
    # One original composition may have multiple later copies; the family label is
    # required so such copies are not treated as independently authored evidence.
    copied_song_family = [
        w for w in jiading_witnesses if "GAO-1220" in w.get("provenance_family", "")
    ]
    if len(copied_song_family) < 2:
        raise ValueError("Expected to preserve provenance family for duplicated Gaoyansun witnesses")

    with (ROOT / "data/toponym_case.schema.json").open(encoding="utf-8") as handle:
        schema = json.load(handle)
    if schema.get("type") != "object":
        raise ValueError("Expected object schema")

    validate_p1j()
    validate_p1k()
    validate_p1l()
    validate_p1m()
    validate_p1n()
    print(f"OK: {len(case_ids)} cases, {len(source_ids)} sources, "
          f"{len(claim_ids)} claims, {len(witness_ids)} inscription witnesses, "
          f"{len(attestation_ids)} name attestations, "
          f"{len(query_ids)} catalog queries, {len(relation_ids)} proposed name relations, "
          f"{len(event_ids)} Qin-Han name events, "
          f"{len(referent_ids)} name referents, {len(ref_relation_ids)} referent links, "
          f"{len(lifecycle_event_ids)} lifecycle events, {len(qiao_transfer_ids)} qiao-name transfers, "
          f"{len(sui_tang_event_ids)} Sui-Tang name events, "
          f"{len(song_yuan_event_ids)} Song-Yuan urban name events, "
          f"{len(industry_port_event_ids)} industry/port name events, "
          f"{len(p1d_claim_update_ids)} P1-D claim lifecycle updates, "
          f"{len(reign_event_ids)} reign-name events, {len(reign_dispute_ids)} source disputes, "
          f"{len(jiading_witness_ids)} Jiading source witnesses")
    print("Reference IDs, CSV and JSON syntax checked.")
    print("This does NOT validate historical facts, epigraphic readings or geographic identification.")


if __name__ == "__main__":
    validate()
