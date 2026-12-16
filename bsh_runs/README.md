# Query Runs

This directory contains generated outputs, not source code.

- `bsh-20261015T-current/` - latest benchmark run; use this first.
- `bsh-20261014T012717Z/` - previous benchmark run for comparison.
- `investigation_current/` - focused investigation output.

For the latest run, start here:

1. `matrix_evaluation.md`
2. `matrix_evaluation.json`
3. `BQ01` ... `BQ08` for individual answers and provenance
4. `llm_judgments/BQ01` ... `BQ08` for Qwen review artifacts

Do not edit generated JSON manually. Re-run the evaluator to regenerate evaluation files.
