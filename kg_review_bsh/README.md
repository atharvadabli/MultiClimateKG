# BSh graph review

Read kg_schema.md for the seven node types and eleven relationship names. Use claude_prompts.md for the two review stages. No Claude judgments are included.

Run `python kg_review_bsh/export.py` from the repository root with PyArrow installed and both regional Parquet snapshots under `climatekg/runtime/india_koppen/regions/IN_{BSH,CWA}_*/graph/parquet_graph/`. The runtime snapshots are local inputs.

The script refreshes regional_inventory.csv and checks.json. It also writes BSH.json and the single-paper P000003.json locally. Both include source passages and are excluded from Git.

Paper IDs are local to a region. Match publications using verified bibliographic details and the source text fingerprints. The structural checks cover relationship endpoints, Claim and Transition FROM/TO counts, Claim scope count and presence of support links for Claims and Transitions. Repeated State IDs are listed by owner. Scientific validity still requires checking the source passages.
