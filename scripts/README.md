# Scripts

- `evaluate_matrix_run.py` - evaluates benchmark outputs and optionally runs the Qwen scientific-correctness reviewer.
- `run_graph_query_validation.ps1` - runs graph/query validation.
- `run_hierarchy_query_examples.py` - runs hierarchy query examples.
- `build_response_comparison.py` - builds comparison data for the evaluation frontend.
- `benchmark_ann_scaling.py` - benchmarks ANN retrieval scaling.
- `validate_single_paper_graph.py` - validates one paper graph.
- `export_indexing_prompt_examples.py` - exports indexing prompt examples.
- `replay_hierarchy_downstream.py` - replays downstream hierarchy processing.

Most scripts should be run from the repository root with:

```powershell
$env:PYTHONPATH = (Get-Location).Path
```
