# India Köppen region layout

The organized region view is under:

`climatekg/runtime/india_koppen/regions/`

It contains four folders:

- `IN_BSH_SEMI_ARID`
- `IN_CWA_HUMID_SUBTROPICAL`
- `IN_AW_TROPICAL_SAVANNA`
- `IN_BWH_HOT_DESERT`

Each region folder uses the same layout:

```text
region/
├── literature/       paper links, screening CSVs, and PDFs
├── graph/            indexed data and parquet graph
├── evaluation/       query matrix and graph-local evaluations
├── runs/             indexed query runs and response evaluations
└── frontend/         region review frontend
```

`IN_BSH_SEMI_ARID` additionally has `matrix_frontend/` for the completed
eight-query response comparison. The indexed BSH and CWA folders use Windows
junctions to the existing canonical locations, so the large graph stores are
not duplicated. Aw and BWh contain their literature sheets and pending
evaluation sheets; their graphs and response runs will be added after manual
paper selection and indexing.
