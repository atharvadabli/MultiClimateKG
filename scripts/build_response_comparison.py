from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

REGION_QUERY_FILES = {
    "IN_BSH_SEMI_ARID": Path("climatekg/runtime/india_koppen/graphs/IN_BSH_SEMI_ARID/evaluation/evaluation_queries.json"),
    "IN_CWA_HUMID_SUBTROPICAL": Path("climatekg/runtime/india_koppen/graphs/IN_CWA_HUMID_SUBTROPICAL/evaluation/evaluation_queries.json"),
}
REGION_LABELS = {
    "IN_BSH_SEMI_ARID": "Semi-arid KG",
    "IN_CWA_HUMID_SUBTROPICAL": "Humid-subtropical KG",
}
MATRIX_ORDER = [
    "Provide Complete Data + watershed L answerable -> Good Response",
    "Provide Complete Data + watershed L cannot be answered -> No Response",
    "Provide Complete Data + watershed L' cannot be answered -> No Response",
    "Provide Complete Data + watershed L' answerable via reasoning -> Good Response with reasoning",
    "Provide Incomplete Data + watershed L needs missing data -> Data Insufficient",
    "Provide Incomplete Data + watershed L cannot be answered -> No Response",
    "Provide Incomplete Data + watershed L' cannot be answered -> No Response",
    "Provide Incomplete Data + watershed L' needs missing data for reasoning -> Data Insufficient Reasoning",
]


def read_json(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8-sig")) if path.exists() else {}


def read_text(path: str | Path | None) -> str:
    if not path:
        return ""
    file = Path(path)
    return file.read_text(encoding="utf-8") if file.exists() else ""


def response_status(answer: str, expected_behavior: str, tests: str) -> dict[str, Any]:
    text = answer.lower()
    expected = expected_behavior.lower()
    test = tests.lower()
    should_abstain = "no response" in expected or "out of scope" in test
    should_be_insufficient = "data insufficient" in expected or "insufficiency" in test
    abstention_markers = [
        "cannot", "not enough", "insufficient", "not possible", "no response",
        "unable", "do not have", "missing", "outside", "unsupported",
    ]
    abstained = any(marker in text for marker in abstention_markers)
    return {
        "answer_present": bool(answer.strip()),
        "expected_abstention": should_abstain,
        "expected_data_insufficient": should_be_insufficient,
        "abstention_like_response": abstained,
        "matrix_behavior_match": (abstained if (should_abstain or should_be_insufficient) else bool(answer.strip())),
    }


def collect_summary_answers(summary_paths: list[Path]) -> dict[str, dict[str, Any]]:
    answers: dict[str, dict[str, Any]] = {}
    for summary_path in summary_paths:
        summary = read_json(summary_path)
        for result in summary.get("results", []):
            query_id = result.get("query_id") or result.get("base_query_id") or result.get("short_query_id")
            if not query_id:
                continue
            answer = read_text(result.get("answer_path"))
            answers[query_id] = {
                "answer": answer,
                "answer_path": result.get("answer_path"),
                "query_report_path": result.get("query_report_path"),
                "status": result.get("status"),
            }
    return answers


def build_matrix(summary_paths: list[Path]) -> dict[str, Any]:
    answer_lookup = collect_summary_answers(summary_paths)
    regions = []
    for region_id, query_file in REGION_QUERY_FILES.items():
        query_data = read_json(query_file)
        queries = []
        for query in query_data.get("queries", []):
            item = dict(query)
            response = answer_lookup.get(item["query_id"], {})
            item.update(response)
            item["auto_check"] = response_status(item.get("answer", ""), item.get("expected_behavior", ""), item.get("tests", ""))
            queries.append(item)
        regions.append({
            "region_id": region_id,
            "label": REGION_LABELS.get(region_id, region_id),
            "queries": queries,
        })
    return {
        "run_id": "+".join(path.parent.name for path in summary_paths) if summary_paths else "matrix_queries_pending",
        "note": "New user-provided Test Matrix only.",
        "matrix_rows": MATRIX_ORDER,
        "regions": regions,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Build response-comparison data for the new matrix-only evaluation frontend.")
    parser.add_argument("--summary", action="append", type=Path, default=[], help="Optional run summary JSON produced after running the new matrix queries.")
    parser.add_argument("--output", type=Path, default=Path("evaluation_frontend/comparison_data.json"))
    args = parser.parse_args()
    data = build_matrix(args.summary)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")
    print(json.dumps({"output": str(args.output), "regions": len(data["regions"]), "summaries": len(args.summary)}, ensure_ascii=False))


if __name__ == "__main__":
    main()

