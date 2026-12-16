# CWA–BSH Knowledge-Graph Comparison

## Scope

This evaluation compares the existing `IN_CWA_HUMID_SUBTROPICAL` and
`IN_BSH_SEMI_ARID` graph artifacts without changing indexing, retrieval, or
synthesis behavior. It evaluates three separable layers:

1. intrinsic graph quality;
2. query-time retrieval and mechanism-path quality;
3. grounded answer quality and the measurable contribution of graph context.

The distinction is necessary because a fluent answer can hide an extraction,
retrieval, provenance, or context-gating failure.

## Research basis

The evaluation design combines the requested RAG-style dimensions with
fine-grained diagnostics. RAGAS motivates faithfulness, answer relevance,
context precision, and context recall. RAGChecker motivates separating
retrieval errors from generation errors. ARES supports using automated
reference-based evaluators, while FActScore motivates breaking long answers
into atomic claims before judging support. Knowledge-graph quality surveys
motivate reporting accuracy, completeness, consistency, provenance, and
downstream usefulness separately.

LLM-as-judge scores are treated as measurements with possible bias, not as
ground truth. The judge is therefore calibrated on a human-reviewed subset,
run with a fixed versioned rubric, and checked for position/order effects.

## Benchmark design

The current eight-row CWA and BSH matrices remain the native benchmark. A
second matched benchmark will pair equivalent intents across regions, while
keeping each region's legitimate scientific setting. The paired benchmark
prevents corpus size or topic mix from being mistaken for graph quality.

Each query is labelled as answerable, answerable with conditional reasoning,
data-insufficient, or out-of-scope. Gold annotations identify the relevant
Contexts, Claims, SourceBlocks, expected answer points, required caveats, and
required abstentions.

## Metrics

### Intrinsic graph metrics

- schema and referential-integrity validity;
- node and edge counts by type and relation;
- provenance coverage for Contexts, Facets, Transitions, and Claims;
- sampled Claim support precision;
- context separation and over-merge/under-merge errors;
- state canonicalization precision;
- contradiction and null-result preservation;
- scientific coverage by mechanism, season, scale, variable, and transition.

### Retrieval metrics

- Context precision and recall against annotated gold Contexts;
- Claim precision/recall at K;
- SourceBlock precision/recall at K;
- ranking nDCG/MRR;
- Claim applicability precision/recall;
- mechanism-path coherence;
- contradiction recall;
- spatial-relation relevance;
- evidence sufficiency.

### Answer metrics

- faithfulness;
- answer relevancy;
- scientific correctness;
- completeness;
- citation correctness and completeness;
- coherence of mechanism reasoning;
- abstention/data-sufficiency correctness;
- spatial-transfer safety;
- preservation of conditional, contradictory, and causal/associative findings.

### Graph contribution

For each paired query, compare:

1. full GraphRAG;
2. no graph context;
3. Claims without graph structure;
4. graph context without full SourceBlock evidence.

The primary contribution score is the paired change in scientific correctness,
faithfulness, citation completeness, and answer completeness. An answer is
classified as graph-dependent only when cited Claim/SourceBlock evidence and
the ablation difference support that conclusion.

## Outputs

The comparison run produces:

- graph inventories for CWA and BSH;
- visualization-ready node/edge JSON exports;
- query-level diagnostic CSV and JSON;
- exact prompt and answer artifact paths;
- judge input/output artifacts;
- side-by-side metric tables;
- aggregate statistics and failure categories;
- representative global, mechanism-path, context, and provenance views.

The initial artifact inventory is deterministic. LLM-judge metrics and gold
retrieval precision/recall are intentionally not fabricated when annotations
or judge outputs are absent.

## Reproducibility

All evaluation configuration, judge prompts, model names, thresholds, random
seeds, artifact paths, and rejection reasons will be saved with each run.
No scientific behavior is changed by the comparison tooling.
