# ClimateKG Workspace Guide

Use this file as the starting point. The project is organized by purpose:

## 1. Read these first

- `AGENTS.md` - project rules for implementation and validation.
- `land_atmosphere_kg_problem_statement.md` - what the system must solve.
- `land_atmosphere_kg_indexing_pipeline.md` - normative PDF/indexing pipeline.
- `land_atmosphere_kg_query_pipeline.md` - normative query/retrieval pipeline.
- `land_atmosphere_kg_project_summary.md` - architecture and context.
- `README.md` - basic project setup and usage.

## 2. Source code

- `climatekg/` - core parsing, extraction, retrieval, query, graph, and LLM code.
- `config/` - pipeline configuration and controlled vocabulary aliases.
- `prompts/` - versioned extraction, query, and synthesis prompts.
- `scripts/` - runnable utilities; see `scripts/README.md`.
- `tests/` - unit and integration tests.
- `visualizer/` and `evaluation_frontend/` - evaluation/reporting interfaces.

## 3. Query and evaluation outputs

- `bsh_runs/` - all generated benchmark/query runs; see `bsh_runs/README.md`.
- `bsh_runs/bsh-20261015T-current/` - latest eight-query benchmark run.
- `bsh_runs/bsh-20261015T-current/matrix_evaluation.md` - easiest human-readable evaluation.
- `bsh_runs/bsh-20261015T-current/matrix_evaluation.json` - machine-readable evaluation.
- `bsh_runs/bsh-20261015T-current/llm_judgments/` - Qwen scientific-correctness artifacts.
- `bsh_runs/bsh-20261015T-current/BQ01` through `BQ08` - one folder per benchmark question.
- `bsh_runs/bsh-20261014T012717Z/` - earlier benchmark run.
- `bsh_runs/investigation_current/` - focused investigation output.

Inside each query folder:

- `answer.md` - final answer produced for that query.
- `query_spec.json` - parsed/enriched query.
- `query_report.json` - complete structured report and provenance.
- `parse/` - parsing and extraction artifacts.
- `synthesis/` - synthesis request, response, and validated output.

## 4. Most useful commands

Run tests:

```powershell
$env:PYTHONPATH = (Get-Location).Path
python -m pytest -q
```

Run deterministic evaluation:

```powershell
$env:PYTHONPATH = (Get-Location).Path
python scripts\evaluate_matrix_run.py --run-root bsh_runs\bsh-20261015T-current
```

Run deterministic evaluation plus Qwen scientific review:

```powershell
$env:PYTHONPATH = (Get-Location).Path
python scripts\evaluate_matrix_run.py `
  --run-root bsh_runs\bsh-20261015T-current `
  --llm-judge `
  --judge-model qwen3.6:27b
```

## 5. Important distinction

`matrix_evaluation.md` tells whether the pipeline met the expected response behavior.
The Qwen review tells whether the answer appears scientifically supported by the supplied Claims and SourceBlocks.
The deterministic provenance/grounding checks remain authoritative.

Generated temporary pytest folders named `pytest-cache-files-*` are test-run leftovers and are not project source or scientific results.
