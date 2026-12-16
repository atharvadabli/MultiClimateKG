# Deterministic CWA vs BSH KG Evaluation

## Purpose

`evaluate_region_kgs.py` compares the complete CWA and BSH Parquet knowledge graphs using deterministic Python code. It does not call an LLM to compare the graphs.

## Run

From the repository root:

```powershell
python scripts\evaluate_region_kgs.py
```

The script writes:

- `climatekg/runtime/evaluation/region_kg_metrics/region_kg_metrics.json`
- `climatekg/runtime/evaluation/region_kg_metrics/region_kg_metrics.csv`

Use the CSV for a spreadsheet or presentation table. Use the JSON when you need the full reproducible report, including query-level diagnostics.

## Data used

The script reads:

- Parquet node tables from the CWA and BSH `parquet_graph` folders.
- Parquet relationship tables from the same folders.
- The eight saved query reports already present for each region.

Therefore, the evaluation reuses the existing CWA and BSH test queries rather than inventing new answers. Each region currently has eight saved query reports.

## Metrics computed by code

### Graph structure

- Node and edge counts
- Node-type counts
- Relationship-type counts
- Graph density
- Average and median degree
- Isolated nodes
- Connected components
- Largest-component size and share

### Graph paths

- Sampled average shortest-path distance
- Sampled diameter
- One-hop, two-hop, and three-hop reach

Shortest-path metrics use a deterministic sample of 80 nodes by default. Change it with:

```powershell
python scripts\evaluate_region_kgs.py --sample-size 200
```

### Provenance and scientific structure

- Claim evidence coverage
- Claim scope coverage
- Claim endpoint coverage
- Context–Facet coverage
- Possible duplicate labels
- Causal and associative relationship counts
- Explicit contradiction relationship count

These are structural/provenance checks. They are not probabilities that a Claim is scientifically true.

### Saved-query diagnostics

- Number of saved queries
- Queries with at least one mechanism path
- Query path success rate
- Queries with grounded synthesis provenance
- Query grounding success rate
- Query warning rate

## Metrics intentionally not fabricated

The report explicitly marks these as not computed:

- Scientific coherence score: requires evidence-aware scientific annotations and a defined scoring rubric.
- Leiden modularity: the script does not silently claim that connected components are Leiden communities.
- Claim truth probability: graph structure cannot provide this.

This makes the evaluation suitable for explaining to a reviewer: the numerical comparison is code-generated, while scientific coherence remains a separately defined validation task.
