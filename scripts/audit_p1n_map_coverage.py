"""Retrieve or audit the four P1-N historical OpenStreetMap query pairs."""

import argparse
import csv
import hashlib
import json
from pathlib import Path
from urllib.parse import urlencode
from urllib.request import Request, urlopen


ROOT = Path(__file__).resolve().parents[1]
ENDPOINT = "https://maps.vk.com/osm/tools/overpass/api/interpreter"
SNAPSHOT = "2023-06-30T23:59:59Z"
REGIONS = {
    "PC": ("浦城县", "350722", 3206294, "27.5210,118.1903,28.3206,118.8332"),
    "JY": ("简阳市", "510185", 2788721, "30.0920,104.1892,30.6465,104.8949"),
    "WQ": ("万全区", "130708", 3295554, "40.6736,114.3457,41.0204,114.8354"),
    "PY": ("番禺区", "440113", 3287618, "22.8604,113.2439,23.0826,113.5701"),
}
NAME_KEYS = ("name", "name:zh", "name:zh-Hans")
RURAL_TAGS = {"village", "hamlet"}
NAME_VARIANTS = {
    "PL-R01": ("叶山村",),
    "PL-R03": ("周家湾",),
    "PL-R04": ("胡家湾",),
    "PL-R05": ("洗马林村",),
    "PL-R06": ("宣平堡村",),
    "PL-R07": ("岳溪",),
    "PL-R08": ("茭塘村", "茭塘"),
}


def query_url(body):
    query = f'[out:json][timeout:45][date:"{SNAPSHOT}"];{body}'
    return ENDPOINT + "?" + urlencode({"data": query})


def read_elements(path, url, fetch):
    if fetch and not path.exists():
        request = Request(url, headers={"User-Agent": "Xiangsee-toponymy-research/1.0"})
        with urlopen(request, timeout=55) as response:
            content = response.read()
        data = json.loads(content)
    else:
        content = path.read_bytes()
        data = json.loads(content)
    if "remark" in data or not isinstance(data.get("elements"), list):
        raise ValueError(f"Incomplete Overpass response in {path}: {data.get('remark')}")
    if fetch and not path.exists():
        path.write_bytes(content)
    elements = sorted(data["elements"], key=lambda row: (row["type"], row["id"]))
    digest = hashlib.sha256(
        json.dumps(elements, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8")
    ).hexdigest()
    return elements, digest


def boundary_rings(members, role):
    segments = [
        [(point["lon"], point["lat"]) for point in member["geometry"]]
        for member in members if member["type"] == "way" and member["role"] == role
    ]
    rings = []
    while segments:
        ring = segments.pop()
        while ring[-1] != ring[0]:
            for index, segment in enumerate(segments):
                if segment[-1] == ring[-1]:
                    segment = segment[::-1]
                if segment[0] == ring[-1]:
                    ring.extend(segment[1:])
                    segments.pop(index)
                    break
            else:
                raise ValueError(f"Boundary has an open {role} ring")
        if len(ring) < 4:
            raise ValueError(f"Boundary has a degenerate {role} ring")
        rings.append(ring)
    return rings


def within_ring(x, y, ring):
    inside = False
    for (x1, y1), (x2, y2) in zip(ring, ring[1:]):
        if (y1 > y) != (y2 > y) and x < x1 + (x2 - x1) * (y - y1) / (y2 - y1):
            inside = not inside
    return inside


def place_names(node):
    return {node["tags"][key] for key in NAME_KEYS if node["tags"].get(key)}


def display_names(node):
    return " / ".join(dict.fromkeys(node["tags"][key] for key in NAME_KEYS if node["tags"].get(key)))


def node_refs(nodes):
    return "|".join(f"{node['id']}:{node['tags']['place']}:{display_names(node)}" for node in nodes)


def audit_region(region, directory, fetch):
    name, county_code, relation_id, bbox = REGIONS[region]
    boundary_url = query_url(f"rel({relation_id});out geom;")
    nodes_url = query_url(f'node["place"]({bbox});out body qt;')
    bounds, boundary_digest = read_elements(directory / f"{region}-boundary.json", boundary_url, fetch)
    raw_nodes, node_digest = read_elements(directory / f"{region}-nodes.json", nodes_url, fetch)
    boundary, = bounds
    tags = boundary["tags"]
    if (boundary["type"], boundary["id"], tags.get("name"), tags.get("admin_level"),
            tags.get("boundary")) != ("relation", relation_id, name, "6", "administrative"):
        raise ValueError(f"Unexpected {region} boundary")
    south, west, north, east = map(float, bbox.split(","))
    bounds = boundary["bounds"]
    if not (south <= bounds["minlat"] <= bounds["maxlat"] <= north
            and west <= bounds["minlon"] <= bounds["maxlon"] <= east):
        raise ValueError(f"{region} query misses part of its boundary")
    if (len({node["id"] for node in raw_nodes}) != len(raw_nodes)
            or any(node["type"] != "node" or not node["tags"].get("place") for node in raw_nodes)):
        raise ValueError(f"Unexpected or duplicate {region} elements")

    outer = boundary_rings(boundary["members"], "outer")
    inner = boundary_rings(boundary["members"], "inner")
    if not outer:
        raise ValueError(f"No outer rings for {region}")
    nodes = [node for node in raw_nodes
             if any(within_ring(node["lon"], node["lat"], ring) for ring in outer)
             and not any(within_ring(node["lon"], node["lat"], ring) for ring in inner)]
    named = [node for node in nodes if place_names(node)]
    village = [node for node in nodes if node["tags"]["place"] == "village"]
    hamlet = [node for node in nodes if node["tags"]["place"] == "hamlet"]
    row = {
        "region": region, "county_name": name, "statistical_county_code": county_code,
        "snapshot_utc": SNAPSHOT, "osm_relation_id": relation_id,
        "osm_division_code": tags.get("division_code", ""), "south_west_north_east": bbox,
        "bbox_place_nodes": len(raw_nodes), "inside_place_nodes": len(nodes),
        "inside_named_place_nodes": len(named), "village_nodes": len(village),
        "hamlet_nodes": len(hamlet), "named_village_nodes": sum(bool(place_names(n)) for n in village),
        "named_hamlet_nodes": sum(bool(place_names(n)) for n in hamlet),
        "boundary_elements_sha256": boundary_digest, "node_elements_sha256": node_digest,
        "boundary_query_url": boundary_url, "nodes_query_url": nodes_url,
    }
    return row, named


def audit_controls(names_by_region):
    with (ROOT / "data/p1l_resident_point_checks.csv").open(encoding="utf-8", newline="") as stream:
        controls = [row for row in csv.DictReader(stream) if row["role"] == "TARGET"]
    for control in controls:
        region, evidence_id = control["region"], control["evidence_id"]
        name = control["name_as_returned"]
        variants = NAME_VARIANTS.get(evidence_id, ())
        nodes = names_by_region[region]
        exact = [node for node in nodes if name in place_names(node)]
        rural = [node for node in exact if node["tags"]["place"] in RURAL_TAGS]
        candidates = [node for node in nodes if place_names(node).intersection(variants)]
        yield {
            "p1l_evidence_id": evidence_id, "region": region, "gazette_edition": control["query_edition"],
            "gazette_place_code": control["place_code"], "gazette_name": name,
            "exact_village_hamlet_nodes": node_refs(rural), "exact_place_nodes": node_refs(exact),
            "searched_variants": "|".join(variants), "variant_place_nodes": node_refs(candidates),
        }


def rural_node_register(names_by_region):
    for region, nodes in names_by_region.items():
        for node in nodes:
            tags = node["tags"]
            if tags["place"] in RURAL_TAGS:
                yield {
                    "region": region, "osm_node_id": node["id"], "snapshot_utc": SNAPSHOT,
                    "place_tag": tags["place"], "name": tags.get("name", ""),
                    "name_zh": tags.get("name:zh", ""), "name_zh_hans": tags.get("name:zh-Hans", ""),
                }


def write_table(path, rows):
    with path.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input_dir", type=Path, help="directory with the eight Overpass JSON responses")
    parser.add_argument("output_dir", type=Path, help="directory for the recomputed CSVs")
    parser.add_argument("--fetch", action="store_true", help="retrieve missing input files sequentially")
    args = parser.parse_args()
    if args.fetch:
        args.input_dir.mkdir(parents=True, exist_ok=True)
    args.output_dir.mkdir(parents=True, exist_ok=True)
    results = {region: audit_region(region, args.input_dir, args.fetch) for region in REGIONS}
    names_by_region = {region: result[1] for region, result in results.items()}
    write_table(args.output_dir / "p1n_map_coverage.csv", [row for row, _ in results.values()])
    write_table(args.output_dir / "p1n_map_rural_nodes.csv", list(rural_node_register(names_by_region)))
    write_table(args.output_dir / "p1n_resident_point_checks.csv", list(audit_controls(names_by_region)))


if __name__ == "__main__":
    main()
