from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from climatekg.evaluation import AblationAnswer
from climatekg.ollama import OllamaClient


SYSTEM = """Answer the scientific user question without access to a knowledge graph, retrieved papers, or external context.
Use only general model knowledge. If the question requests exact local, historical, operational, or spatially transferred values,
state that the information is insufficient rather than inventing values. Return only JSON with an `answer` string."""


def read_json(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8-sig"))


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate no-graph ablation answers for saved query reports.")
    parser.add_argument("--graph-root", type=Path, default=Path("climatekg/runtime/india_koppen/graphs"))
    parser.add_argument("--output", type=Path, default=Path("climatekg/runtime/evaluation/kg_comparison/ablations"))
    parser.add_argument("--model", default="qwen3.6:27b")
    parser.add_argument("--limit", type=int, default=1)
    parser.add_argument("--region", choices=("CWA", "BSH"), default="CWA")
    args = parser.parse_args()
    region_root = args.graph_root / ("IN_CWA_HUMID_SUBTROPICAL" if args.region == "CWA" else "IN_BSH_SEMI_ARID")
    reports = sorted(region_root.rglob("query_report.json"))[: args.limit]
    client = OllamaClient()
    for report_path in reports:
        report = read_json(report_path)
        query = ((report.get("query_spec") or {}).get("user_question") or report.get("query_id") or "")
        artifact_dir = args.output / args.region / str(report.get("query_id") or report_path.parent.name)
        result = client.structured(
            stage="kg_ablation",
            system=SYSTEM,
            user=query,
            schema=AblationAnswer,
            model=args.model,
            temperature=0.0,
            thinking="no",
            artifact_dir=artifact_dir,
            paper_id=args.region,
            input_block_ids=[],
        )
        (artifact_dir / "answer.md").write_text(result.answer, encoding="utf-8")
        print(json.dumps({"region": args.region, "query_id": report.get("query_id"), "answer_path": str((artifact_dir / 'answer.md').resolve())}, ensure_ascii=False))


if __name__ == "__main__":
    main()
