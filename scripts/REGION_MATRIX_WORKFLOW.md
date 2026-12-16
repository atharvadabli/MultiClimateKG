# Region matrix workflow

The BSH revised matrix is stored at:

`climatekg/runtime/india_koppen/graphs/IN_BSH_SEMI_ARID/evaluation/evaluation_queries.json`

Run it with `run_region_matrix.py`. The runner maps matrix rows in order to
`BQ01` through `BQ08` and writes a self-contained directory:

```text
bsh_runs/bsh-<run-id>/
├── matrix_input.json       # exact matrix used for this run
├── run_summary.json        # status and matrix-to-BQ mapping
├── matrix_evaluation.json  # scripted expected-vs-observed comparison
├── matrix_evaluation.md    # readable comparison report
└── q/BQ##/
    ├── query_report.json   # complete structured query result
    ├── answer.md           # generated answer
    ├── query_spec.json     # parsed query context
    ├── parse/              # query parsing model artifacts
    └── synthesis/          # final synthesis model artifacts
```

The comparison is run with `evaluate_matrix_run.py`. Its matrix-match result
is a deterministic response-boundary check; the generated answer remains
traceable through `query_report.json`, Claims, and SourceBlocks. The optional
`--llm-judge` mode is a separate evidence-bounded scientific review and does
not replace the deterministic checks.
