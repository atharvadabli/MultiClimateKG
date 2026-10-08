from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

CATEGORY_ORDER = [
    "Evidence Retrieval",
    "Contextual Reasoning",
    "Boundary Handling",
    "Spatial / Decision Support",
]
REGION_LABELS = {
    "IN_BSH_SEMI_ARID": "Semi-arid KG",
    "IN_CWA_HUMID_SUBTROPICAL": "Humid-subtropical KG",
}
REGION_CODES = {
    "IN_BSH_SEMI_ARID": "B",
    "IN_CWA_HUMID_SUBTROPICAL": "C",
}


def read_json(path: str | Path) -> dict[str, Any]:
    file = Path(path)
    return json.loads(file.read_text(encoding="utf-8")) if file.exists() else {}


def read_text(path: str | Path) -> str:
    file = Path(path)
    return file.read_text(encoding="utf-8") if file.exists() else ""


def is_abstention(answer: str, category: str) -> bool:
    if category != "Boundary Handling":
        return False
    text = answer.lower()
    abstention_markers = [
        "cannot be estimated",
        "cannot estimate",
        "not possible",
        "cannot determine",
        "not possible to determine",
        "no calibrated",
        "no station",
        "no future",
        "without local",
        "without site-specific",
        "absence of",
        "not provide daily",
        "does not provide",
    ]
    exact_markers = ["exact", "2045", "2050", "15:00", "10 june 2010", "monthly precipitation", "wet-bulb"]
    return any(marker in text for marker in abstention_markers) and any(marker in text for marker in exact_markers)


def response_metrics(report: dict[str, Any], answer: str) -> dict[str, Any]:
    source_blocks = report.get("source_blocks") or {}
    paths = report.get("paths") or []
    candidates = report.get("claim_candidates") or []
    context_candidates = report.get("context_candidates") or []
    synthesis = report.get("synthesis") or {}
    spec = report.get("query_spec") or {}
    facets = ((spec.get("context") or {}).get("facets") or [])
    top_context_score = None
    if context_candidates:
        top_context_score = (context_candidates[0].get("context_similarity") or {}).get("overall_score")
    return {
        "answer_characters": len(answer),
        "answer_words": len(answer.split()),
        "context_facets": len(facets),
        "context_candidates": len(context_candidates),
        "top_context_score": top_context_score,
        "claim_candidates": len(candidates),
        "paths": len(paths),
        "source_blocks": sum(len(values) for values in source_blocks.values()),
        "grounded_items": len(synthesis.get("items") or []),
        "provenance_claims": len(synthesis.get("provenance") or {}),
        "warnings": report.get("warnings") or [],
        "mode": spec.get("mode"),
    }


def check_response(result: dict[str, Any]) -> dict[str, Any]:
    report = read_json(result["query_report_path"])
    answer = read_text(result["answer_path"])
    category = result["category"]
    spec = report.get("query_spec") or {}
    facets = ((spec.get("context") or {}).get("facets") or [])
    candidates = report.get("claim_candidates") or []
    candidate_ids = {row.get("claim_id") for row in candidates}
    paths = report.get("paths") or []
    path_claims = {claim_id for path in paths for claim_id in path.get("claim_ids", [])}
    blocks = report.get("source_blocks") or {}
    block_ids = {block.get("id") for values in blocks.values() for block in values}
    synthesis = report.get("synthesis") or {}
    provenance = synthesis.get("provenance") or {}
    warnings = report.get("warnings") or []
    answer_failed = answer.strip().lower().startswith("retrieved evidence could not support")
    abstention = is_abstention(answer, category)
    limitation_items = [item for item in synthesis.get("items") or [] if item.get("kind") == "limitation"]

    checks: list[dict[str, Any]] = []

    def add(name: str, passed: bool, detail: str, weight: int = 1) -> None:
        checks.append({"name": name, "passed": bool(passed), "detail": detail, "weight": weight})

    add("answer_present", bool(answer.strip()) and not answer_failed, f"chars={len(answer)} failed_message={answer_failed}")
    add("ranked_claims_present", bool(candidate_ids) or abstention, f"claim_candidates={len(candidate_ids)} abstention={abstention}")
    add("paths_present_or_abstention", bool(paths) or abstention, f"paths={len(paths)} abstention={abstention}")
    add("paths_use_ranked_claims", path_claims <= candidate_ids, f"path_claims={len(path_claims)} unranked={sorted(path_claims - candidate_ids)[:5]}")
    add("source_blocks_or_user_limitation", bool(block_ids) or (abstention and bool(limitation_items)), f"source_blocks={len(block_ids)} limitation_items={len(limitation_items)}", 2)
    add("synthesis_items_present", bool(synthesis.get("items")), f"items={len(synthesis.get('items') or [])}")
    add("synthesis_provenance_or_limitation", bool(provenance) or (abstention and bool(limitation_items)), f"provenance_claims={len(provenance)} limitation_items={len(limitation_items)}", 2)
    provenance_claims = set(provenance)
    add("provenance_claims_in_paths_or_candidates", provenance_claims <= (path_claims | candidate_ids), f"unsupported_claims={sorted(provenance_claims - (path_claims | candidate_ids))[:5]}")
    provenance_block_ids = {block_id for entry in provenance.values() for block_id in entry.get("source_block_ids", [])}
    add("provenance_blocks_selected", provenance_block_ids <= block_ids, f"unsupported_blocks={sorted(provenance_block_ids - block_ids)[:5]}", 2)
    if facets:
        add("context_gate_enabled", report.get("context_gate_disabled_reason") is None, f"disabled_reason={report.get('context_gate_disabled_reason')}")
        applicable = [path for path in paths if path.get("A_path") is not None]
        add("path_applicability_known_or_abstention", bool(applicable) or abstention, f"known_applicable_paths={len(applicable)} total_paths={len(paths)} abstention={abstention}")
    else:
        add("missing_context_recorded", True, "query had no parsed context facets")
    add("grounding_warning_absent_or_abstention", "FINAL_GROUNDING_VALIDATION_FAILED" not in warnings or abstention, f"warnings={warnings} abstention={abstention}", 2)
    add("boundary_abstention_success", category != "Boundary Handling" or abstention, f"category={category} abstention={abstention}", 2)

    earned = sum(item["weight"] for item in checks if item["passed"])
    possible = sum(item["weight"] for item in checks)
    score = round(100 * earned / possible) if possible else 0
    label = "strong" if score >= 85 else "partial" if score >= 65 else "weak"
    return {
        "grounding_score": score,
        "grounding_label": label,
        "abstention_success": abstention,
        "checks": checks,
        "derived_counts": {
            "context_facets": len(facets),
            "claim_candidates": len(candidate_ids),
            "path_claims": len(path_claims),
            "source_blocks": len(block_ids),
            "synthesis_items": len(synthesis.get("items") or []),
            "provenance_claims": len(provenance),
            "warnings": warnings,
            "answer_failed_message": answer_failed,
        },
    }


def build_comparison(summary_paths: list[Path]) -> dict[str, Any]:
    merged_results: dict[tuple[str, str, str], dict[str, Any]] = {}
    run_ids = []
    artifact_roots = []
    for path in summary_paths:
        summary = read_json(path)
        run_ids.append(summary.get("run_id", path.parent.name))
        artifact_roots.append(summary.get("artifact_root", str(path.parent)))
        for result in summary.get("results", []):
            key = (result["region_id"], result["base_query_id"], result["variant"])
            merged_results[key] = result
    results = list(merged_results.values())

    by_region_base: dict[tuple[str, str], dict[str, Any]] = {}
    for item in results:
        key = (item["region_id"], item["base_query_id"])
        by_region_base.setdefault(
            key,
            {"region_id": item["region_id"], "base_query_id": item["base_query_id"], "category": item["category"], "variants": {}},
        )
        answer = read_text(item["answer_path"])
        report = read_json(item["query_report_path"])
        variant_name = "with_data" if item["variant"] == "query_with_data" else "without_data"
        by_region_base[key]["variants"][variant_name] = {
            "short_query_id": item["short_query_id"],
            "question": item["question"],
            "answer": answer,
            "answer_path": item["answer_path"],
            "query_report_path": item["query_report_path"],
            "metrics": response_metrics(report, answer),
            "auto_evaluation": check_response(item),
        }

    regions = []
    for region_id, label in REGION_LABELS.items():
        queries = [value for (rid, _), value in by_region_base.items() if rid == region_id]
        queries.sort(key=lambda query: CATEGORY_ORDER.index(query["category"]))
        for query in queries:
            with_data = query["variants"].get("with_data", {})
            without_data = query["variants"].get("without_data", {})
            if with_data and without_data:
                query["pair_evaluation"] = {
                    "with_data_more_context": with_data["metrics"].get("context_facets", 0) >= without_data["metrics"].get("context_facets", 0),
                    "with_data_grounding_score": with_data["auto_evaluation"].get("grounding_score", 0),
                    "without_data_grounding_score": without_data["auto_evaluation"].get("grounding_score", 0),
                    "grounding_delta_with_minus_without": with_data["auto_evaluation"].get("grounding_score", 0) - without_data["auto_evaluation"].get("grounding_score", 0),
                    "claim_delta_with_minus_without": with_data["metrics"].get("claim_candidates", 0) - without_data["metrics"].get("claim_candidates", 0),
                    "source_block_delta_with_minus_without": with_data["metrics"].get("source_blocks", 0) - without_data["metrics"].get("source_blocks", 0),
                    "interpretation": _pair_interpretation(with_data, without_data),
                }
        regions.append({"region_id": region_id, "label": label, "code": REGION_CODES[region_id], "queries": queries})

    category_pairs = []
    for category in CATEGORY_ORDER:
        category_pairs.append(
            {
                "category": category,
                "regions": [
                    {"region_id": region["region_id"], "label": region["label"], "code": region["code"], "query": next(q for q in region["queries"] if q["category"] == category)}
                    for region in regions
                    if any(q["category"] == category for q in region["queries"])
                ],
            }
        )

    return {
        "run_id": "+".join(run_ids),
        "artifact_root": " + ".join(artifact_roots),
        "total": len(results),
        "complete": sum(item.get("status") == "complete" for item in results),
        "errors": sum(item.get("status") == "error" for item in results),
        "regions": regions,
        "categories": CATEGORY_ORDER,
        "category_pairs": category_pairs,
        "rubric": _rubric(),
        "auto_evaluation_explanation": {
            "what_is_verified": [
                "answer is non-empty and not the generic unsupported-answer message",
                "ranked claim candidates and paths exist, unless this is a correct Boundary Handling abstention",
                "selected SourceBlocks exist, or limitation-only abstention is grounded in user-stated missing-data facets",
                "synthesis items include provenance or user-facet-backed limitation items",
                "provenance claim IDs and SourceBlock IDs match selected evidence",
                "context gating and path applicability are present when required, unless abstention is the correct behavior",
                "final grounding warning is absent or overridden by correct abstention",
            ],
            "what_is_not_verified_automatically": [
                "whether the scientific interpretation is expert-correct",
                "whether the prose is sufficiently complete for publication",
                "whether all relevant literature was retrieved",
            ],
        },
    }


def _pair_interpretation(with_data: dict[str, Any], without_data: dict[str, Any]) -> str:
    with_score = with_data["auto_evaluation"].get("grounding_score", 0)
    without_score = without_data["auto_evaluation"].get("grounding_score", 0)
    if with_score > without_score:
        return "With-data response has stronger automatic verification."
    if without_score > with_score:
        return "Without-data response has stronger automatic verification."
    return "Both variants have equal automatic verification score."


def _rubric() -> list[dict[str, str]]:
    return [
        {"id": "evidence_grounding", "label": "Evidence grounding", "help": "Claims are supported with paper/claim/source provenance or limitation is grounded in user-stated missing data."},
        {"id": "completeness", "label": "Completeness", "help": "Answer covers all parts of the question."},
        {"id": "context_use", "label": "Context use", "help": "Answer uses area characteristics and data availability correctly."},
        {"id": "scientific_correctness", "label": "Scientific correctness", "help": "Mechanisms, directions, qualifiers, and uncertainty are preserved."},
        {"id": "boundary_handling", "label": "Boundary handling", "help": "Unsupported exact values are rejected or limited."},
        {"id": "tradeoffs", "label": "Contrasts and tradeoffs", "help": "Sign reversals, missing data, and incompatible contexts are not flattened."},
        {"id": "usefulness", "label": "Answer usefulness", "help": "Answer is direct, clear, and useful for the persona."},
    ]


def main() -> None:
    parser = argparse.ArgumentParser(description="Build ClimateKG response-comparison data for the frontend.")
    parser.add_argument("--summary", action="append", type=Path, required=True, help="Run summary JSON. May be passed multiple times; later summaries override matching region/query/variant records.")
    parser.add_argument("--output", type=Path, default=Path("evaluation_frontend/comparison_data.json"))
    args = parser.parse_args()
    data = build_comparison(args.summary)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")
    print(json.dumps({"output": str(args.output), "runs": [str(path) for path in args.summary], "responses": data["total"]}, ensure_ascii=False))


if __name__ == "__main__":
    main()
