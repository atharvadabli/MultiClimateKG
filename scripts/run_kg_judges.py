from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from climatekg.evaluation import EvaluationJudgment, JUDGE_SYSTEM_PROMPT, judge_payload
from climatekg.ollama import OllamaClient
from climatekg.utils import write_json


def read_json(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8-sig"))


def query_reports(root: Path) -> list[Path]:
    return sorted(root.rglob("query_report.json"))


def main() -> None:
    parser = argparse.ArgumentParser(description="Run evidence-bounded LLM judgments over saved CWA/BSH query reports.")
    parser.add_argument("--graph-root", type=Path, default=Path("climatekg/runtime/india_koppen/graphs"))
    parser.add_argument("--output", type=Path, default=Path("climatekg/runtime/evaluation/kg_comparison/judgments"))
    parser.add_argument("--model", default="qwen3.6:27b")
    parser.add_argument("--limit", type=int, default=0)
    parser.add_argument("--region", choices=("CWA", "BSH", "ALL"), default="ALL")
    parser.add_argument("--ablation-root", type=Path, default=Path("climatekg/runtime/evaluation/kg_comparison/ablations"))
    args = parser.parse_args()

    roots = {
        "CWA": args.graph_root / "IN_CWA_HUMID_SUBTROPICAL",
        "BSH": args.graph_root / "IN_BSH_SEMI_ARID",
    }
    selected: list[tuple[str, Path]] = []
    for region, root in roots.items():
        if args.region not in ("ALL", region):
            continue
        selected.extend((region, path) for path in query_reports(root))
    if args.limit:
        selected = selected[: args.limit]

    client = OllamaClient()
    results = []
    for region, report_path in selected:
        report = read_json(report_path)
        query = ((report.get("query_spec") or {}).get("user_question") or report.get("query_id") or "")
        answer = str(report.get("answer") or "")
        ablation_path = args.ablation_root / region / str(report.get("query_id") or report_path.parent.name) / "answer.md"
        ablation_answer = ablation_path.read_text(encoding="utf-8") if ablation_path.exists() else None
        payload = judge_payload(query=query, report=report, answer=answer, ablation_answer=ablation_answer)
        artifact_dir = args.output / region / str(report.get("query_id") or report_path.parent.name)
        judged = client.structured(
            stage="kg_judge",
            system=JUDGE_SYSTEM_PROMPT,
            user=json.dumps(payload, ensure_ascii=False, indent=2),
            schema=EvaluationJudgment,
            model=args.model,
            temperature=0.0,
            thinking="no",
            artifact_dir=artifact_dir,
            paper_id=region,
            input_block_ids=[str(item.get("id")) for blocks in (report.get("source_blocks") or {}).values() for item in (blocks or []) if item.get("id")],
        )
        result = {"region": region, "query_id": report.get("query_id"), "report_path": str(report_path.resolve()), **judged.model_dump()}
        write_json(artifact_dir / "judgment.json", result)
        results.append(result)
        print(json.dumps({"region": region, "query_id": report.get("query_id"), "judgment": str((artifact_dir / 'judgment.json').resolve())}, ensure_ascii=False))

    write_json(args.output / "summary.json", {"model": args.model, "count": len(results), "results": results})


if __name__ == "__main__":
    main()
