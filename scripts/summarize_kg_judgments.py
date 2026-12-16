from __future__ import annotations

import argparse
import json
from pathlib import Path
from statistics import mean
from typing import Any


METRICS = ("faithfulness", "answer_relevancy", "context_precision", "context_recall", "coherence", "scientific_correctness", "citation_correctness", "citation_completeness", "abstention_safety", "spatial_transfer_safety")


def main() -> None:
    parser = argparse.ArgumentParser(description="Summarize saved CWA/BSH LLM-judge results.")
    parser.add_argument("--root", type=Path, default=Path("climatekg/runtime/evaluation/kg_comparison/judgments"))
    parser.add_argument("--output", type=Path, default=Path("climatekg/runtime/evaluation/kg_comparison/judgment_summary.json"))
    args = parser.parse_args()
    by_region: dict[str, list[dict[str, Any]]] = {}
    for path in sorted(args.root.glob("*/*/judgment.json")):
        result = json.loads(path.read_text(encoding="utf-8-sig"))
        by_region.setdefault(str(result["region"]), []).append(result)
    summary: dict[str, Any] = {"regions": {}, "judged_queries": sum(len(rows) for rows in by_region.values())}
    for region, rows in sorted(by_region.items()):
        summary["regions"][region] = {
            "query_count": len(rows),
            "averages": {metric: mean(float(row[metric]["score"]) for row in rows) for metric in METRICS},
            "graph_used_rate": mean(bool(row.get("graph_used")) for row in rows),
            "graph_helped_rate": mean(bool(row.get("graph_helped")) for row in rows),
            "graph_hurt_rate": mean(bool(row.get("graph_hurt")) for row in rows),
            "queries": [{"query_id": row["query_id"], **{metric: row[metric]["score"] for metric in METRICS}, "graph_used": row.get("graph_used"), "graph_helped": row.get("graph_helped"), "graph_hurt": row.get("graph_hurt")} for row in rows],
        }
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(summary, indent=2, ensure_ascii=False), encoding="utf-8")
    print(json.dumps(summary, ensure_ascii=False))


if __name__ == "__main__":
    main()
