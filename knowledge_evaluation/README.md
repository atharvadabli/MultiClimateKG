# ClimateKG paper splits and evidence coverage

Start with the [BSh review](BSH/README.md) and [Cwa replication](CWA/README.md). The [independent audit](independent_review/README.md) is a separate experiment. Use the [seven-node and eleven-relationship schema](../kg_review_bsh/kg_schema.md) to read the graphs.

## Which evidence survives a split?

The two regions each contain 12 papers. Within each region we assign complete papers to a surface group or an atmospheric group by the main question we want to examine. These are curated choices. A surface study can also report air temperature, and a circulation study can report soil moisture. We preserve these overlapping findings.

| Region and study focus | Papers | Claims | All selected evidence | Some | None |
|---|---:|---:|---:|---:|---:|
| [BSh surface processes](BSH/surface_water_energy_and_vegetation/) | 7 | 84 | 6 | 3 | 3 |
| [BSh atmospheric responses](BSH/air_temperature_and_monsoon/) | 5 | 73 | 6 | 3 | 3 |
| [Cwa surface processes](CWA/surface_water_energy_and_vegetation/) | 6 | 80 | 6 | 3 | 3 |
| [Cwa atmospheric responses](CWA/air_temperature_and_monsoon/) | 6 | 88 | 6 | 3 | 3 |

Each regional benchmark includes 12 evidence questions plus three negative controls. The questions deliberately exercise six single-group cases, three overlapping cases and three two-study comparisons. Both complete graphs contain all twelve selected evidence sets by construction. The split counts reflect question design. They cannot establish that one KG or climate performs better.

For example, the BSh surface group contains the seasonal basin evapotranspiration result. The atmospheric group contains the 925 hPa wind anomaly. Together they support a comparison of two studies. A causal chain from one result to the other would require independently compatible contexts and explicit mechanism evidence.

## How to read results

1. In a topic folder, read papers.csv for the study focus, source metadata and counts. Treat journal mastheads and extracted DOIs as provisional.
2. Look up a question in coverage.csv. Each inner list gives alternative Claim IDs for one requirement. All requirements must be covered for full credit. None means none of these selected references survived. Other evidence may exist.
3. Follow each ID into scientific_relationships.csv for the source and target States, relation, scope, finding and passage IDs with pages. These are extracted findings. The references are a pilot key selected from the graphs, subject to independent source review.
4. Read structure.csv for graph counts. The audit checks allowed typed endpoints, paper membership on edges, FROM and TO cardinality, Claim scope count and existence of support links for Claims and Transitions. Scientific accuracy needs a separate audit.
5. The equal_size_baselines.csv files enumerate every possible first group of the chosen size. The other group is its complement. BSh has 792 choices and Cwa has 924 ordered choices. These rows count evidence availability using frozen Claims. They do not measure generated answer quality.

## Reproduce from the repository root

Use the existing project Python environment with PyArrow and FAISS. Regional data must already be under climatekg/runtime/india_koppen/regions/IN_*/graph/parquet_graph. Only use this assignment with the inventories listed here. Paper IDs are regional. Validate fingerprints against [the original inventory](../kg_review_bsh/regional_inventory.csv) before changing snapshots.

~~~powershell
python -m knowledge_evaluation.graphs build
python -m knowledge_evaluation.review
python -m knowledge_evaluation.blind
python -m unittest discover -s tests -p test_knowledge_evaluation.py
python -m knowledge_evaluation.graphs run --region BSH
python -m knowledge_evaluation.graphs run --region CWA
python -m knowledge_evaluation.graphs run --region BSH --graphs without_station_basin_and_monsoon_studies
~~~

Each subset has its own Parquet tables and rebuilt FAISS indexes. Existing regional extraction, canonical State labels and embeddings are reused. This tests access to indexed evidence. It cannot measure independent end-to-end reindexing or exclude influence from earlier normalization.

Live runs use the project Qwen configuration. They preserve query reports and stage artifacts under local/runs/REGION/GROUP/QUESTION. Completed reports are skipped on resume. Use a fresh output directory after changing a question or graph. Check citations, scope, omitted findings and unsupported statements before assigning answer labels. No API keys, raw passages or local graph binaries belong in the published results.

## Live answer review

[Run summaries](live_runs.csv) show whether selected reference Claims appeared among candidates and synthesis supports. These indicators do not grade correctness. Read the [scientific review log](scientific_review.md) for a verified example of a scope error despite correct evidence retrieval. Refresh the summary and answer files with `python -m knowledge_evaluation.results`.
