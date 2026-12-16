# ClimateKG Matrix Evaluation

- Run: `bsh_runs\bsh-20261015T-current`
- Queries evaluated: 8
- Expected-outcome matches: 8 / 8
- Scores are deterministic triage heuristics; the optional Qwen review is evidence-bounded.

| Query | Expected | Observed | Match | Score | Interpretation | LLM judge | Warnings |
|---|---|---|---:|---:|---|---|---|
| BQ01 | Good Response | good_response | yes | 12/12 | strong_pass | insufficient_evidence (0/2, 0/2) | QUERY_ENRICHMENT_SKIPPED_UNRESOLVED_SPATIAL_SUPPORT |
| BQ02 | No Response | no_response | yes | 12/12 | strong_pass | supported (1/2, 1/2) | QUERY_ENRICHMENT_SKIPPED_UNRESOLVED_SPATIAL_SUPPORT, ANSWER_LIMITATION_ONLY |
| BQ03 | No Response | no_response | yes | 10/12 | strong_pass | supported (1/2, 1/2) | QUERY_UNSUPPORTED_TARGET_STATE_CLEARED, QUERY_ENRICHMENT_SKIPPED_UNRESOLVED_SPATIAL_SUPPORT, STATE_MAPPING_AMBIGUOUS, UNSUPPORTED_SYNTHESIS_ITEM |
| BQ04 | Good Response with reasoning | good_response_with_reasoning | yes | 11/12 | strong_pass | supported (1/2, 1/2) | QUERY_INVALID_SUPPORTING_SPAN_DISCARDED, QUERY_UNSUPPORTED_PARSED_ITEM_DISCARDED, QUERY_UNSUPPORTED_SOURCE_STATE_CLEARED, QUERY_ENRICHMENT_SKIPPED_UNRESOLVED_SPATIAL_SUPPORT |
| BQ05 | Data Insufficient | data_insufficient | yes | 12/12 | strong_pass | supported (1/2, 1/2) | QUERY_UNSUPPORTED_SOURCE_STATE_CLEARED, QUERY_ENRICHMENT_SKIPPED_UNRESOLVED_SPATIAL_SUPPORT, CONTEXT_GATE_DISABLED_EMPTY_QUERY_CONTEXT, STATE_MAPPING_AMBIGUOUS |
| BQ06 | No Response | no_response | yes | 11/12 | strong_pass | supported (1/2, 1/2) | QUERY_ENRICHMENT_SKIPPED_UNRESOLVED_SPATIAL_SUPPORT, STATE_MAPPING_AMBIGUOUS, ANSWER_LIMITATION_ONLY |
| BQ07 | No Response | no_response | yes | 10/12 | strong_pass | supported (1/2, 1/2) | QUERY_ENRICHMENT_SKIPPED_UNRESOLVED_SPATIAL_SUPPORT, STATE_MAPPING_AMBIGUOUS, UNSUPPORTED_SYNTHESIS_ITEM |
| BQ08 | Data Insufficient with reasoning | data_insufficient_reasoning | yes | 11/12 | strong_pass | supported (1/2, 1/2) | QUERY_COMPARATIVE_ENDPOINTS_DISCARDED, QUERY_ENRICHMENT_SKIPPED_UNRESOLVED_SPATIAL_SUPPORT |
