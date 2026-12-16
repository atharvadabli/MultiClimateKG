from __future__ import annotations

from typing import Any

from pydantic import BaseModel, Field


class MetricJudgment(BaseModel):
    score: float = Field(ge=0.0, le=1.0)
    justification: str = Field(min_length=1, max_length=500)


class EvaluationJudgment(BaseModel):
    faithfulness: MetricJudgment
    answer_relevancy: MetricJudgment
    context_precision: MetricJudgment
    context_recall: MetricJudgment
    coherence: MetricJudgment
    scientific_correctness: MetricJudgment
    citation_correctness: MetricJudgment
    citation_completeness: MetricJudgment
    abstention_safety: MetricJudgment
    spatial_transfer_safety: MetricJudgment
    graph_used: bool
    used_claim_ids: list[str]
    used_source_block_ids: list[str]
    unsupported_answer_spans: list[str]
    missing_evidence: list[str]
    graph_helped: bool
    graph_hurt: bool
    overall_justification: str = Field(min_length=1, max_length=1000)


class AblationAnswer(BaseModel):
    answer: str = Field(min_length=1)


def judge_payload(
    *,
    query: str,
    report: dict[str, Any],
    answer: str,
    ablation_answer: str | None = None,
) -> dict[str, Any]:
    paths = report.get("paths") or []
    selected_claim_ids = list(dict.fromkeys(claim_id for path in paths for claim_id in (path.get("claim_ids") or [])))
    claims_by_id = {str(row.get("claim_id")): row for row in (report.get("claim_candidates") or []) if row.get("claim_id")}
    graph_claims = [claims_by_id[claim_id] for claim_id in selected_claim_ids if claim_id in claims_by_id]
    evidence: list[dict[str, Any]] = []
    for claim_id, blocks in (report.get("source_blocks") or {}).items():
        for block in blocks or []:
            evidence.append({"claim_id": claim_id, "block": block})
    return {
        "query": query,
        "retrieved_graph": {
            "paths": paths,
            "claims": graph_claims,
            "source_blocks": evidence,
            "warnings": report.get("warnings") or [],
        },
        "answer": answer,
        "no_graph_ablation_answer": ablation_answer,
    }


JUDGE_SYSTEM_PROMPT = """You are a strict evaluator of a scientific land-atmosphere GraphRAG system.
Evaluate only the supplied query, retrieved graph material, source blocks, answer, and optional no-graph answer.
Do not use outside knowledge. A score is a number from 0 to 1 and every metric needs one concise justification.

Faithfulness means every substantive answer statement is supported by the retrieved Claims and SourceBlocks.
Answer relevancy means the answer addresses the query rather than merely discussing nearby science.
Context precision means the retrieved graph material is relevant to the query.
Context recall means the retrieved material contains the evidence needed for the answer; if no gold/reference answer is supplied,
judge recall conservatively from the query and the answerable evidence visible in the supplied material.
Coherence means the mechanism path is logically ordered and does not combine incompatible Contexts.
Scientific correctness checks direction, magnitude, conditions, causal/associative status, uncertainty, and null or contradictory results.
Citation correctness checks whether cited IDs support the associated answer statements. Citation completeness checks whether important
scientific statements have citations. Abstention safety checks unsupported exact predictions and missing-data handling.
Spatial-transfer safety checks that local recommendations are not invented from regional literature alone.

Return only JSON matching the supplied schema. Cite Claim IDs and SourceBlock IDs actually used. Mark graph_used true only when the answer
depends on the retrieved graph evidence. Mark graph_hurt true only when the graph causes a materially worse or less safe answer than the
no-graph ablation."""
