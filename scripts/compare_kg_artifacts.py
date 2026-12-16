from __future__ import annotations

import argparse
import csv
import json
from collections import Counter
from collections import deque
from pathlib import Path
from typing import Any

import pyarrow.parquet as pq


REGIONS = {
    "CWA": "IN_CWA_HUMID_SUBTROPICAL",
    "BSH": "IN_BSH_SEMI_ARID",
}
OBJECT_TABLES = ("papers", "contexts", "facets", "transitions", "claims", "states", "source_blocks")


def read_json(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8-sig"))


def rows(path: Path) -> list[dict[str, Any]]:
    return pq.read_table(path).to_pylist()


def artifact_paths(graph_root: Path) -> tuple[Path, Path]:
    parquet_root = graph_root / "parquet_graph"
    if not (parquet_root / "manifest.json").exists():
        raise FileNotFoundError(f"Missing parquet graph manifest: {parquet_root / 'manifest.json'}")
    return parquet_root, graph_root / "queries"


def graph_inventory(graph_root: Path) -> dict[str, Any]:
    parquet_root, _ = artifact_paths(graph_root)
    manifest = read_json(parquet_root / "manifest.json")
    table_counts = {name: int(pq.read_metadata(parquet_root / f"{name}.parquet").num_rows) for name in OBJECT_TABLES}
    relationship_rows = rows(parquet_root / "relationships.parquet")
    relation_counts = Counter(str(row.get("relationship_type", "UNKNOWN")) for row in relationship_rows)

    provenance = {}
    for table_name in ("contexts", "facets", "transitions", "claims"):
        table_rows = rows(parquet_root / f"{table_name}.parquet")
        with_evidence = sum(bool(row.get("evidence_block_ids_json") or row.get("evidence_block_ids")) for row in table_rows)
        provenance[table_name] = {
            "objects": len(table_rows),
            "with_evidence": with_evidence,
            "coverage": with_evidence / len(table_rows) if table_rows else 1.0,
        }

    degree = Counter()
    for row in relationship_rows:
        degree[str(row.get("source_id"))] += 1
        degree[str(row.get("target_id"))] += 1

    return {
        "graph_root": str(graph_root.resolve()),
        "manifest": manifest,
        "table_counts": table_counts,
        "relationship_count": len(relationship_rows),
        "relationship_counts": dict(sorted(relation_counts.items())),
        "provenance": provenance,
        "degree_summary": {
            "nodes_with_edges": len(degree),
            "max_degree": max(degree.values(), default=0),
            "mean_degree": sum(degree.values()) / len(degree) if degree else 0.0,
        },
    }


def first_request_path(query_dir: Path) -> str | None:
    candidates = sorted(query_dir.rglob("*.attempt0.request.json"))
    return str(candidates[0].resolve()) if candidates else None


def query_diagnostic(report_path: Path) -> dict[str, Any]:
    report = read_json(report_path)
    paths = report.get("paths") or []
    path_claims = [claim_id for path in paths for claim_id in (path.get("claim_ids") or [])]
    source_blocks = report.get("source_blocks") or {}
    selected_block_ids = [block_id for claim_blocks in source_blocks.values() for block_id in (claim_blocks or [])]
    if selected_block_ids and isinstance(selected_block_ids[0], dict):
        selected_block_ids = [str(item.get("id") or item.get("block_id")) for item in selected_block_ids]
    context_ids = [str(item.get("context_id")) for item in (report.get("context_candidates") or []) if item.get("context_id")]
    claim_candidates = report.get("claim_candidates") or []
    query_dir = report_path.parent
    return {
        "query_id": report.get("query_id", query_dir.name),
        "report_path": str(report_path.resolve()),
        "answer_path": str((query_dir / "answer.md").resolve()) if (query_dir / "answer.md").exists() else None,
        "prompt_path": first_request_path(query_dir),
        "answer_characters": len(str(report.get("answer") or "")),
        "context_candidates": len(context_ids),
        "claim_candidates": len(claim_candidates),
        "paths": len(paths),
        "claims_per_path_max": max((len(path.get("claim_ids") or []) for path in paths), default=0),
        "mechanism_hops_max": max((max(0, len(path.get("claim_ids") or []) - 1) for path in paths), default=0),
        "claims_in_paths": len(set(path_claims)),
        "source_blocks": len(set(selected_block_ids)),
        "triples_retrieved": len(set(path_claims)),
        "synthesis_items": len((report.get("synthesis") or {}).get("items") or []),
        "synthesis_provenance_claims": len((report.get("synthesis") or {}).get("provenance") or {}),
        "warnings": report.get("warnings") or [],
        "answer": report.get("answer") or "",
    }


def query_inventory(graph_root: Path) -> list[dict[str, Any]]:
    artifact_paths(graph_root)
    # Existing runs use both ``queries/`` and ``evaluation/runs/`` layouts.
    # Scan the graph root so the comparison remains format-compatible with
    # both historical and current evaluation artifacts.
    reports = sorted(graph_root.rglob("query_report.json"))
    return [query_diagnostic(path) for path in reports]


def visualization_payload(graph_root: Path, limit: int = 1500) -> dict[str, Any]:
    parquet_root, _ = artifact_paths(graph_root)
    nodes: list[dict[str, Any]] = []
    for table_name in OBJECT_TABLES:
        for row in rows(parquet_root / f"{table_name}.parquet")[:limit]:
            node_id = str(row.get("id"))
            label = table_name.removesuffix("s").upper()
            text = row.get("label") or row.get("statement") or row.get("title") or row.get("notion") or node_id
            nodes.append({"id": node_id, "type": label, "label": str(text)[:180]})
    edges = [
        {
            "source": str(row.get("source_id")),
            "target": str(row.get("target_id")),
            "type": str(row.get("relationship_type")),
        }
        for row in rows(parquet_root / "relationships.parquet")[: limit * 4]
    ]
    total_nodes = sum(int(pq.read_metadata(parquet_root / f"{table_name}.parquet").num_rows) for table_name in OBJECT_TABLES)
    total_edges = int(pq.read_metadata(parquet_root / "relationships.parquet").num_rows)
    return {"nodes": nodes, "edges": edges, "truncated": len(nodes) < total_nodes or len(edges) < total_edges}


def write_csv(path: Path, records: list[dict[str, Any]]) -> None:
    if not records:
        path.write_text("", encoding="utf-8")
        return
    fields = sorted({key for record in records for key in record})
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields, extrasaction="ignore")
        writer.writeheader()
        for record in records:
            writer.writerow({key: json.dumps(value, ensure_ascii=False) if isinstance(value, list) else value for key, value in record.items()})


def main() -> None:
    parser = argparse.ArgumentParser(description="Build comparable inventories and query diagnostics for the CWA and BSH KGs.")
    parser.add_argument("--root", type=Path, default=Path("climatekg/runtime/india_koppen/graphs"))
    parser.add_argument("--output", type=Path, default=Path("climatekg/runtime/evaluation/kg_comparison"))
    parser.add_argument("--visualization-limit", type=int, default=1500)
    args = parser.parse_args()

    args.output.mkdir(parents=True, exist_ok=True)
    comparison: dict[str, Any] = {"regions": {}, "method": {"llm_judge": "not run", "retrieval_metrics": "diagnostic only until gold annotations are supplied"}}
    all_queries: list[dict[str, Any]] = []
    for label, region in REGIONS.items():
        graph_root = args.root / region
        inventory = graph_inventory(graph_root)
        queries = query_inventory(graph_root)
        comparison["regions"][label] = {"region_id": region, "inventory": inventory, "queries": queries}
        all_queries.extend([{**query, "kg": label} for query in queries])
        (args.output / f"{label.lower()}_graph.json").write_text(json.dumps(visualization_payload(graph_root, args.visualization_limit), indent=2, ensure_ascii=False), encoding="utf-8")

    (args.output / "comparison.json").write_text(json.dumps(comparison, indent=2, ensure_ascii=False), encoding="utf-8")
    write_csv(args.output / "query_diagnostics.csv", all_queries)
    print(json.dumps({"output": str(args.output.resolve()), "regions": list(comparison["regions"]), "query_count": len(all_queries)}, ensure_ascii=False))


if __name__ == "__main__":
    main()
