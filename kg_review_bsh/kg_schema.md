# ClimateKG review schema v1

Based on ClimateKG_corrected (3) (1).pptx slides 5–8 and the indexing specification. Each JSON graph contains nodes grouped by type and directed edges (source_id, relationship_type, target_id, paper_id). IDs are regional. Owner paper IDs indicate contributing records. Shared State IDs may have multiple owner rows. Compare concept and state before diagnosing duplication. Embeddings, paths and ingestion metadata are omitted. Fields ending in _json contain serialized data.

## Seven node types

| Type | Meaning | Key fields besides id |
|---|---|---|
| Paper | Publication with provisional extracted metadata | title, doi, year |
| SourceBlock | Checkable passage | paper_id, page, text, section_path |
| Context | Study setting or regime | label, parent_ids, spatial_support_json |
| Facet | One contextual property | context_id, domain, notion, description, origin |
| Transition | Change between two settings | from_context_id, to_context_id, description |
| Claim | Finding linking two States within a scope | scope_type, scope_id, from_json, to_json, relation, description, conditioning_facet_ids, evidence_block_ids |
| State | Scientific variable or process and its condition in one node | concept, state, aliases |

## Eleven relationship names

| Name | Allowed directed endpoints | Meaning |
|---|---|---|
| IN_PAPER | SourceBlock → Paper | Passage origin |
| HAS_CONTEXT | Paper → Context | Study setting |
| PARENT_OF | Context → Context | Broader to narrower setting |
| HAS_FACET | Context → Facet | Setting detail |
| HAS_TRANSITION | Paper → Transition | Change studied |
| HAS_CLAIM | Paper → Claim | Finding reported |
| FROM | Claim → State or Transition → Context | Starting concept or initial setting |
| TO | Claim → State or Transition → Context | Result or final setting |
| SCOPED_TO | Claim → Context or Claim → Transition | Where the finding applies |
| CONDITIONED_BY | Claim → Facet | Optional condition material to applicability |
| SUPPORTED_BY | Claim, Context, Transition or Facet → SourceBlock | Direct supporting passage |

Each Claim has one FROM, one TO and exactly one scope. Each Transition has one FROM and one TO. Check direct evidence for both. Trace each finding through SUPPORTED_BY and IN_PAPER. Check inline IDs against edges and inspect derived provenance where applicable. A State pair alone does not establish causation. Preserve associations, nulls, contradictions and conditional effects. Require compatible contexts before connecting findings. Unknown conditions do not establish incompatibility.
