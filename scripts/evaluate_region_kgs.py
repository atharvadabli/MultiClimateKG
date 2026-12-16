"""Deterministic CWA-vs-BSH knowledge-graph evaluation.

This script reads the Parquet graph tables and saved query reports directly.
It does not call an LLM and does not assign a scientific-truth score.
"""

from __future__ import annotations

import argparse
import csv
import json
import math
from collections import Counter, deque
from pathlib import Path
from statistics import median
from typing import Any

import pyarrow.parquet as pq


REGIONS = {
    "CWA": Path("climatekg/runtime/india_koppen/graphs/IN_CWA_HUMID_SUBTROPICAL"),
    "BSH": Path("climatekg/runtime/india_koppen/graphs/IN_BSH_SEMI_ARID"),
}
TABLES = ("papers", "contexts", "facets", "transitions", "claims", "states", "source_blocks")


def read_rows(path: Path, columns: list[str] | None = None) -> list[dict[str, Any]]:
    return pq.read_table(path, columns=columns).to_pylist()


def read_json(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8-sig"))


def safe_ratio(numerator: int | float, denominator: int | float) -> float | None:
    return float(numerator) / float(denominator) if denominator else None


def query_reports(region_root: Path) -> list[dict[str, Any]]:
    reports = []
    for path in sorted(region_root.rglob("query_report.json")):
        report = read_json(path)
        reports.append({
            "query_id": report.get("query_id", path.parent.name),
            "path": str(path.resolve()),
            "paths": len(report.get("paths") or []),
            "claim_candidates": len(report.get("claim_candidates") or []),
            "source_blocks": sum(len(blocks or []) for blocks in (report.get("source_blocks") or {}).values()),
            "synthesis_provenance_claims": len((report.get("synthesis") or {}).get("provenance") or {}),
            "warnings": len(report.get("warnings") or []),
        })
    return reports


def bfs_metrics(nodes: list[str], adjacency: dict[str, set[str]], sample_size: int) -> dict[str, float | int | None]:
    sampled = nodes[:sample_size]
    total_distance = 0
    pair_count = 0
    max_distance = 0
    hop_counts = Counter()
    for start in sampled:
        distances = {start: 0}
        queue: deque[str] = deque([start])
        while queue:
            current = queue.popleft()
            for neighbor in adjacency.get(current, set()):
                if neighbor not in distances:
                    distances[neighbor] = distances[current] + 1
                    queue.append(neighbor)
        for target, distance in distances.items():
            if target == start:
                continue
            total_distance += distance
            pair_count += 1
            max_distance = max(max_distance, distance)
            if distance <= 3:
                hop_counts[distance] += 1
    return {
        "sample_size": len(sampled),
        "average_shortest_path_distance_sample": safe_ratio(total_distance, pair_count),
        "sampled_diameter": max_distance,
        "one_hop_reach": safe_ratio(hop_counts[1], pair_count),
        "two_hop_reach": safe_ratio(hop_counts[1] + hop_counts[2], pair_count),
        "three_hop_reach": safe_ratio(hop_counts[1] + hop_counts[2] + hop_counts[3], pair_count),
        "reachable_pairs_sample": pair_count,
    }


def component_metrics(nodes: list[str], adjacency: dict[str, set[str]]) -> dict[str, int | float | None]:
    unseen = set(nodes)
    sizes = []
    while unseen:
        start = unseen.pop()
        component = {start}
        queue = deque([start])
        while queue:
            current = queue.popleft()
            for neighbor in adjacency.get(current, set()):
                if neighbor in unseen:
                    unseen.remove(neighbor)
                    component.add(neighbor)
                    queue.append(neighbor)
        sizes.append(len(component))
    sizes.sort(reverse=True)
    return {
        "connected_components": len(sizes),
        "largest_component_nodes": sizes[0] if sizes else 0,
        "largest_component_share": safe_ratio(sizes[0] if sizes else 0, len(nodes)),
        "component_size_median": median(sizes) if sizes else None,
    }


def evaluate_region(label: str, region_root: Path, sample_size: int) -> dict[str, Any]:
    parquet_root = region_root / "parquet_graph"
    if not (parquet_root / "manifest.json").exists():
        raise FileNotFoundError(f"Missing Parquet graph: {parquet_root}")

    node_rows: dict[str, list[dict[str, Any]]] = {
        "PAPER": read_rows(parquet_root / "papers.parquet", ["id", "title"]),
        "CONTEXT": read_rows(parquet_root / "contexts.parquet", ["id", "evidence_block_ids"]),
        "FACET": read_rows(parquet_root / "facets.parquet", ["id", "context_id", "evidence_block_ids"]),
        "TRANSITION": read_rows(parquet_root / "transitions.parquet", ["id", "from_context_id", "to_context_id", "evidence_block_ids"]),
        "CLAIM": read_rows(parquet_root / "claims.parquet", ["id", "scope_id", "relation", "conditioning_facet_ids", "evidence_block_ids", "from_json", "to_json"]),
        "STATE": read_rows(parquet_root / "states.parquet", ["id", "concept", "state"]),
        "SOURCE_BLOCK": read_rows(parquet_root / "source_blocks.parquet", ["id"]),
    }
    nodes = [str(row["id"]) for rows in node_rows.values() for row in rows]
    node_ids = set(nodes)
    relationship_rows = read_rows(parquet_root / "relationships.parquet", ["source_id", "target_id", "relationship_type"])
    relationships = [row for row in relationship_rows if str(row["source_id"]) in node_ids and str(row["target_id"]) in node_ids]
    adjacency = {node_id: set() for node_id in nodes}
    for row in relationships:
        source, target = str(row["source_id"]), str(row["target_id"])
        adjacency[source].add(target)
        adjacency[target].add(source)

    relation_counts = Counter(str(row["relationship_type"]) for row in relationships)
    degree_values = [len(adjacency[node_id]) for node_id in nodes]
    claims = node_rows["CLAIM"]
    contexts = node_rows["CONTEXT"]
    facets = node_rows["FACET"]
    transitions = node_rows["TRANSITION"]
    claim_ids = {str(row["id"]) for row in claims}
    evidence_edge_claims = {str(row["id"]) for row in claims if row.get("evidence_block_ids")}
    scope_edge_claims = {str(row["source_id"]) for row in relationships if row["relationship_type"] == "SCOPED_TO"}
    endpoint_edge_claims = {
        str(row["id"]) for row in claims if row.get("from_json") and row.get("to_json")
    }
    contexts_with_facets = {str(row["source_id"]) for row in relationships if row["relationship_type"] == "HAS_FACET"}
    context_ids = {str(row["id"]) for row in contexts}
    contexts_with_facets &= context_ids
    possible_pairs = len(nodes) * (len(nodes) - 1)
    duplicate_labels = Counter()
    for node_type, rows in node_rows.items():
        for row in rows:
            value = row.get("title") or row.get("concept") or row.get("state") or row.get("id")
            key = f"{node_type}:{str(value).strip().lower()}"
            duplicate_labels[key] += 1
    duplicate_nodes = sum(count - 1 for count in duplicate_labels.values() if count > 1)
    reports = query_reports(region_root)
    query_metrics = {
        "saved_query_count": len(reports),
        "queries_with_paths": sum(report["paths"] > 0 for report in reports),
        "query_path_success_rate": safe_ratio(sum(report["paths"] > 0 for report in reports), len(reports)),
        "queries_with_grounded_synthesis": sum(report["synthesis_provenance_claims"] > 0 for report in reports),
        "query_grounding_success_rate": safe_ratio(sum(report["synthesis_provenance_claims"] > 0 for report in reports), len(reports)),
        "queries_with_warnings": sum(report["warnings"] > 0 for report in reports),
        "query_warning_rate": safe_ratio(sum(report["warnings"] > 0 for report in reports), len(reports)),
    }
    result = {
        "region": label,
        "region_root": str(region_root.resolve()),
        "source": "Parquet graph tables and saved query_report.json files",
        "llm_used_for_evaluation": False,
        "node_counts": {key: len(rows) for key, rows in node_rows.items()},
        "relationship_count": len(relationships),
        "relationship_counts": dict(sorted(relation_counts.items())),
        "structure": {
            "nodes": len(nodes),
            "edges": len(relationships),
            "density": safe_ratio(2 * len(relationships), possible_pairs),
            "average_degree": safe_ratio(2 * len(relationships), len(nodes)),
            "median_degree": median(degree_values) if degree_values else None,
            "isolated_nodes": sum(value == 0 for value in degree_values),
            **component_metrics(nodes, adjacency),
        },
        "paths": bfs_metrics(nodes, adjacency, sample_size),
        "provenance": {
            "claim_evidence_coverage": safe_ratio(len(evidence_edge_claims & claim_ids), len(claim_ids)),
            "claim_scope_coverage": safe_ratio(len(scope_edge_claims & claim_ids), len(claim_ids)),
            "claim_endpoint_coverage": safe_ratio(len(endpoint_edge_claims), len(claim_ids)),
            "context_facet_coverage": safe_ratio(len(contexts_with_facets), len(context_ids)),
            "possible_duplicate_labels": duplicate_nodes,
        },
        "relation_types": {
            "causal": sum(1 for row in claims if str(row.get("relation", "")).lower() == "causal"),
            "associative": sum(1 for row in claims if str(row.get("relation", "")).lower() == "associative"),
            "contradiction": sum(value for key, value in relation_counts.items() if "CONTRAD" in key.upper()),
        },
        "query_evaluation": query_metrics,
        "query_reports": reports,
        "not_computed": {
            "scientific_coherence_score": "Requires evidence-aware scientific annotations; graph topology alone cannot provide it.",
            "leiden_modularity": "This script does not run Leiden; it reports deterministic connectivity and path metrics.",
            "claim_truth_probability": "Not a valid graph metric.",
        },
    }
    return result


def flatten_metrics(report: dict[str, Any]) -> list[dict[str, Any]]:
    rows = []
    for group_name in ("structure", "paths", "provenance", "relation_types", "query_evaluation"):
        for metric, value in report[group_name].items():
            rows.append({"region": report["region"], "group": group_name, "metric": metric, "value": value})
    return rows


def main() -> None:
    parser = argparse.ArgumentParser(description="Deterministically compare the CWA and BSH ClimateKG graph artifacts.")
    parser.add_argument("--output-root", type=Path, default=Path("climatekg/runtime/evaluation/region_kg_metrics"))
    parser.add_argument("--sample-size", type=int, default=80, help="Number of nodes sampled for shortest-path metrics.")
    args = parser.parse_args()
    args.output_root.mkdir(parents=True, exist_ok=True)
    reports = {label: evaluate_region(label, root, args.sample_size) for label, root in REGIONS.items()}
    combined = {"evaluation": "deterministic_region_kg_metrics_v1", "sample_size": args.sample_size, "llm_used_for_evaluation": False, "regions": reports}
    (args.output_root / "region_kg_metrics.json").write_text(json.dumps(combined, indent=2, ensure_ascii=False), encoding="utf-8")
    rows = [row for report in reports.values() for row in flatten_metrics(report)]
    with (args.output_root / "region_kg_metrics.csv").open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=["region", "group", "metric", "value"])
        writer.writeheader()
        writer.writerows(rows)
    for label, report in reports.items():
        print(json.dumps({"region": label, "nodes": report["structure"]["nodes"], "edges": report["structure"]["edges"], "queries": report["query_evaluation"]["saved_query_count"]}, ensure_ascii=False))
    print(json.dumps({"json": str((args.output_root / 'region_kg_metrics.json').resolve()), "csv": str((args.output_root / 'region_kg_metrics.csv').resolve())}, ensure_ascii=False))


if __name__ == "__main__":
    main()
