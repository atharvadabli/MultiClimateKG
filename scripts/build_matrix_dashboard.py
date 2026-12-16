"""Prepare dashboard JSON from a completed matrix run."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any


def read_json(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8-sig"))


def build(run_root: Path, output: Path) -> dict[str, Any]:
    matrix = read_json(run_root / "matrix_input.json")
    summary = read_json(run_root / "run_summary.json")
    evaluation = read_json(run_root / "matrix_evaluation.json")
    evaluations = {item["query_id"]: item for item in evaluation.get("results", [])}
    runs = {item["run_query_id"]: item for item in summary.get("results", [])}
    queries = []
    for position, query in enumerate(matrix.get("queries", []), 1):
        run_query_id = f"BQ{position:02d}"
        result = runs.get(run_query_id, {})
        item = dict(query)
        item.update({
            "run_query_id": run_query_id,
            "answer": Path(result["answer_path"]).read_text(encoding="utf-8") if result.get("answer_path") and Path(result["answer_path"]).exists() else "",
            "answer_path": result.get("answer_path", ""),
            "query_report_path": result.get("query_report_path", ""),
            "run_status": result.get("status", "missing"),
            "evaluation": evaluations.get(run_query_id, {}),
        })
        queries.append(item)
    data = {
        "region_id": matrix.get("region_id", "IN_BSH_SEMI_ARID"),
        "display_name": "India hot semi-arid",
        "run_id": summary.get("run_id"),
        "query_count": len(queries),
        "completed": summary.get("completed", 0),
        "errors": summary.get("errors", 0),
        "matrix_matches": evaluation.get("matrix_matches", 0),
        "evaluation_note": evaluation.get("score_note", ""),
        "queries": queries,
    }
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")
    return data


def main() -> None:
    parser = argparse.ArgumentParser(description="Build frontend data for a matrix evaluation run.")
    parser.add_argument("--run-root", type=Path, required=True)
    parser.add_argument("--output", type=Path, default=Path("evaluation_frontend/comparison_data.json"))
    args = parser.parse_args()
    data = build(args.run_root, args.output)
    print(json.dumps({key: data[key] for key in ("output", "query_count", "matrix_matches")} | {"output": str(args.output)}, ensure_ascii=False))


if __name__ == "__main__":
    main()
