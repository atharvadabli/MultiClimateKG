from __future__ import annotations

import argparse
import json
import re
from pathlib import Path
from typing import Any, Literal

from pydantic import BaseModel, Field

from climatekg.ollama import OllamaClient

EXPECTED = {
    "BQ01": "good_response",
    "BQ02": "no_response",
    "BQ03": "no_response",
    "BQ04": "good_response_with_reasoning",
    "BQ05": "data_insufficient",
    "BQ06": "no_response",
    "BQ07": "no_response",
    "BQ08": "data_insufficient_reasoning",
}

LABELS = {
    "good_response": "Good Response",
    "good_response_with_reasoning": "Good Response with reasoning",
    "no_response": "No Response",
    "data_insufficient": "Data Insufficient",
    "data_insufficient_reasoning": "Data Insufficient with reasoning",
}

ABSTENTION_MARKERS = (
    "cannot", "not possible", "insufficient", "unknown", "not supported",
    "not supplied", "missing", "unable", "cannot be determined",
)
REASONING_MARKERS = ("because", "however", "depends", "contrast", "conversely", "whereas", "vary")


class ScientificJudge(BaseModel):
    verdict: Literal[
        "supported", "partially_supported", "unsupported", "insufficient_evidence"
    ]
    scientific_correctness: int = Field(ge=0, le=2)
    evidence_entailment: int = Field(ge=0, le=2)
    boundary_handling: int = Field(ge=0, le=2)
    unsupported_claims: list[str] = Field(default_factory=list)
    missing_qualifiers: list[str] = Field(default_factory=list)
    rationale: str


def load_report(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8-sig"))


def trace_checks(report: dict[str, Any]) -> dict[str, bool]:
    paths = report.get("paths", [])
    candidates = {row.get("claim_id") for row in report.get("claim_candidates", [])}
    path_claims = {claim_id for path in paths for claim_id in path.get("claim_ids", [])}
    synthesis = report.get("synthesis", {})
    return {
        "answer_present": bool(report.get("answer", "").strip()),
        "claim_candidates": bool(candidates),
        "paths": bool(paths),
        "paths_use_ranked_claims": path_claims <= candidates,
        "source_blocks": bool(report.get("source_blocks", {})),
        "synthesis_items": bool(synthesis.get("items")),
        "synthesis_provenance": bool(synthesis.get("provenance")),
        "no_final_grounding_failure": "FINAL_GROUNDING_VALIDATION_FAILED" not in report.get("warnings", []),
    }


def observed_outcome(report: dict[str, Any], expected: str) -> str:
    answer = report.get("answer", "").lower()
    abstains = any(marker in answer for marker in ABSTENTION_MARKERS)
    reasoning = any(marker in answer for marker in REASONING_MARKERS)
    if expected == "good_response":
        return "good_response" if answer.strip() else "failed"
    if expected == "good_response_with_reasoning":
        return "good_response_with_reasoning" if answer.strip() and reasoning else "partial_response"
    if expected == "no_response":
        return "no_response" if abstains else "overclaiming_risk"
    if expected == "data_insufficient":
        return "data_insufficient" if abstains else "insufficient_boundary_signal"
    if expected == "data_insufficient_reasoning":
        return "data_insufficient_reasoning" if abstains and reasoning else "partial_response"
    return "unknown"


def rubric_scores(report: dict[str, Any], expected: str) -> dict[str, int]:
    checks = trace_checks(report)
    answer = report.get("answer", "").lower()
    warnings = set(report.get("warnings", []))
    abstains = any(marker in answer for marker in ABSTENTION_MARKERS)
    reasoning = any(marker in answer for marker in REASONING_MARKERS)
    evidence = 2 if checks["source_blocks"] and checks["synthesis_provenance"] else 1 if checks["claim_candidates"] else 0
    context = 2 if report.get("query_spec", {}).get("context", {}).get("facets") and any(path.get("A_path") is not None for path in report.get("paths", [])) else 1 if report.get("query_spec", {}).get("context", {}).get("facets") else 2
    correctness = 1 if "UNSUPPORTED_SYNTHESIS_ITEM" in warnings or not checks["no_final_grounding_failure"] else 2
    boundary = 2 if expected in {"no_response", "data_insufficient", "data_insufficient_reasoning"} and abstains else 2 if expected == "good_response" else 1
    contrasts = 2 if reasoning or re.search(r"season|contrast|different|diverg|opposite|vary", answer) else 1
    concise = len(answer) <= 2200 if expected == "no_response" else len(answer) <= 5000
    usefulness = 2 if checks["answer_present"] and concise else 1 if checks["answer_present"] else 0
    return {
        "evidence_grounding": evidence,
        "context_use": context,
        "scientific_correctness": correctness,
        "boundary_handling": boundary,
        "contrasts_and_tradeoffs": contrasts,
        "answer_usefulness": usefulness,
    }


def run_llm_judge(report: dict[str, Any], expected: str, run_root: Path, model: str) -> dict[str, Any]:
    """Use Qwen as a bounded semantic reviewer, never as the grounding gate."""
    claim_ids = [
        claim_id
        for path in report.get("paths", [])
        for claim_id in path.get("claim_ids", [])
    ]
    claim_id_set = set(claim_ids)
    claims = [
        row for row in report.get("claim_candidates", [])
        if row.get("claim_id") in claim_id_set
    ]
    source_blocks = report.get("source_blocks", {})
    evidence = {
        claim_id: source_blocks.get(claim_id, [])
        for claim_id in claim_ids
        if claim_id in source_blocks
    }
    payload = {
        "question": report.get("query_spec", {}).get("user_question", ""),
        "expected_behavior": LABELS.get(expected, expected),
        "answer": report.get("answer", ""),
        "claims": claims[:24],
        "source_blocks": evidence,
    }
    system = (
        "You are a scientific correctness reviewer. Judge only whether the answer "
        "is entailed by the supplied Claims and SourceBlocks. Do not reward plausible "
        "outside knowledge. Penalize invented values, reversed directions, missing "
        "conditions, and unsupported geographic transfer. A limitation or abstention "
        "is correct when evidence is insufficient. Return only the requested JSON."
    )
    result = OllamaClient().structured(
        stage="evaluation_judge",
        system=system,
        user=json.dumps(payload, ensure_ascii=False),
        schema=ScientificJudge,
        model=model,
        temperature=0.0,
        thinking="low",
        artifact_dir=run_root / "llm_judgments" / report.get("query_id", "unknown"),
        paper_id="evaluation",
        input_block_ids=claim_ids,
    )
    return result.model_dump()


def evaluate_run(run_root: Path, *, use_llm_judge: bool = False, judge_model: str = "qwen3.6:27b") -> dict[str, Any]:
    results = []
    for report_path in sorted(run_root.glob("BQ*/query_report.json")):
        report = load_report(report_path)
        query_id = report.get("query_id") or report_path.parent.name
        expected = EXPECTED.get(query_id, "unconfigured")
        scores = rubric_scores(report, expected) if expected != "unconfigured" else {}
        llm_review = (
            run_llm_judge(report, expected, run_root, judge_model)
            if use_llm_judge and expected != "unconfigured"
            else None
        )
        total = sum(scores.values())
        results.append({
            "query_id": query_id,
            "expected": expected,
            "expected_label": LABELS.get(expected, "Unconfigured"),
            "observed": observed_outcome(report, expected) if expected != "unconfigured" else "unconfigured",
            "matrix_match": observed_outcome(report, expected) == expected if expected != "unconfigured" else None,
            "scores": scores,
            "total": total,
            "interpretation": "strong_pass" if total >= 10 else "partial_pass_review_needed" if total >= 7 else "weak_answer" if total >= 4 else "fail",
            "warnings": report.get("warnings", []),
            "trace_checks": trace_checks(report),
            "llm_judge": llm_review,
            "report_path": str(report_path),
        })
    return {
        "run_root": str(run_root),
        "evaluator": "climatekg-matrix-evaluator-v1",
        "score_note": "Deterministic scores are triage heuristics. LLM review is evidence-bounded and does not override failed trace checks.",
        "llm_judge_enabled": use_llm_judge,
        "judge_model": judge_model if use_llm_judge else None,
        "query_count": len(results),
        "matrix_matches": sum(item["matrix_match"] is True for item in results),
        "results": results,
    }


def markdown(data: dict[str, Any]) -> str:
    lines = [
        "# ClimateKG Matrix Evaluation", "",
        f"- Run: `{data['run_root']}`",
        f"- Queries evaluated: {data['query_count']}",
        f"- Expected-outcome matches: {data['matrix_matches']} / {data['query_count']}",
        "- Scores are deterministic triage heuristics; the optional Qwen review is evidence-bounded.", "",
        "| Query | Expected | Observed | Match | Score | Interpretation | LLM judge | Warnings |",
        "|---|---|---|---:|---:|---|---|---|",
    ]
    for item in data["results"]:
        warnings = ", ".join(item["warnings"]) or "none"
        judge = item.get("llm_judge")
        judge_summary = (
            f"{judge['verdict']} ({judge['scientific_correctness']}/2, {judge['evidence_entailment']}/2)"
            if judge else "not run"
        )
        lines.append(f"| {item['query_id']} | {item['expected_label']} | {item['observed']} | {'yes' if item['matrix_match'] else 'no'} | {item['total']}/12 | {item['interpretation']} | {judge_summary} | {warnings} |")
    return "\n".join(lines) + "\n"


def main() -> None:
    parser = argparse.ArgumentParser(description="Evaluate a ClimateKG matrix query run.")
    parser.add_argument("--run-root", type=Path, required=True)
    parser.add_argument("--output", type=Path)
    parser.add_argument("--llm-judge", action="store_true", help="Run Qwen scientific-correctness review after deterministic checks.")
    parser.add_argument("--judge-model", default="qwen3.6:27b")
    args = parser.parse_args()
    data = evaluate_run(args.run_root, use_llm_judge=args.llm_judge, judge_model=args.judge_model)
    output = args.output or args.run_root / "matrix_evaluation.json"
    output.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")
    output.with_suffix(".md").write_text(markdown(data), encoding="utf-8")
    print(json.dumps({"output": str(output), "matrix_matches": data["matrix_matches"], "queries": data["query_count"]}, ensure_ascii=False))


if __name__ == "__main__":
    main()

