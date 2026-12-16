"""Run a region-specific evaluation matrix and preserve auditable artifacts."""

from __future__ import annotations

import argparse
import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from climatekg.parquet_graph import ParquetGraph
from climatekg.query import run_query


def load_matrix(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8-sig"))


def run_matrix(matrix_path: Path, graph_root: Path, output_root: Path) -> dict[str, Any]:
    matrix = load_matrix(matrix_path)
    queries = matrix.get("queries", [])
    if len(queries) != 8:
        raise ValueError(f"Expected eight revised-matrix queries, found {len(queries)}")
    output_root = output_root.resolve()
    output_root.mkdir(parents=True, exist_ok=True)
    graph = ParquetGraph(graph_root)
    papers, indexes = graph.read_corpus(), graph.read_indexes()
    results: list[dict[str, Any]] = []
    manifest_queries: list[dict[str, Any]] = []
    for position, matrix_query in enumerate(queries, 1):
        run_query_id = f"BQ{position:02d}"
        artifact_dir = output_root / "q" / run_query_id
        artifact_dir.mkdir(parents=True, exist_ok=True)
        manifest_queries.append({"run_query_id": run_query_id, "matrix_query_id": matrix_query["query_id"], "expected_behavior": matrix_query.get("expected_behavior", ""), "matrix_row": matrix_query.get("matrix_row", ""), "artifact_dir": str(artifact_dir)})
        try:
            report = run_query(matrix_query["query"], run_query_id, papers, output_root / "q", indexes=indexes)
            results.append({"matrix_query_id": matrix_query["query_id"], "run_query_id": run_query_id, "status": "complete", "target_climate_variable": matrix_query.get("target_climate_variable"), "matrix_row": matrix_query.get("matrix_row"), "answer_chars": len(report.get("answer", "")), "artifact_dir": str(artifact_dir), "answer_path": str(artifact_dir / "answer.md"), "query_report_path": str(artifact_dir / "query_report.json")})
        except Exception as exc:  # preserve failures and continue through the matrix
            results.append({"matrix_query_id": matrix_query["query_id"], "run_query_id": run_query_id, "status": "error", "error": f"{type(exc).__name__}: {exc}", "artifact_dir": str(artifact_dir)})
    summary = {"run_id": output_root.name, "generated_at": datetime.now(timezone.utc).isoformat(), "region": matrix.get("region_id"), "matrix": str(matrix_path.resolve()), "graph_root": str(graph_root.resolve()), "output_root": str(output_root), "query_count": len(queries), "completed": sum(item["status"] == "complete" for item in results), "errors": sum(item["status"] == "error" for item in results), "query_mapping": manifest_queries, "results": results}
    (output_root / "run_summary.json").write_text(json.dumps(summary, indent=2, ensure_ascii=False), encoding="utf-8")
    (output_root / "matrix_input.json").write_text(json.dumps(matrix, indent=2, ensure_ascii=False), encoding="utf-8")
    return summary


def main() -> None:
    parser = argparse.ArgumentParser(description="Run a region-specific eight-row ClimateKG evaluation matrix.")
    parser.add_argument("--matrix", type=Path, required=True)
    parser.add_argument("--graph-root", type=Path, required=True)
    parser.add_argument("--output-root", type=Path, required=True)
    args = parser.parse_args()
    summary = run_matrix(args.matrix, args.graph_root, args.output_root)
    print(json.dumps({key: summary[key] for key in ("run_id", "query_count", "completed", "errors")}, ensure_ascii=False))


if __name__ == "__main__":
    main()
