# India Koppen Regional KG Progress

This branch records the India Koppen regional Knowledge Graph progress while
keeping the large generated runtime artifacts local.

## Current regional folders

Runtime artifacts are stored locally under:

- `climatekg/runtime/india_koppen/literature/IN_BSH_SEMI_ARID`
- `climatekg/runtime/india_koppen/literature/IN_CWA_HUMID_SUBTROPICAL`
- `climatekg/runtime/india_koppen/graphs/IN_BSH_SEMI_ARID`
- `climatekg/runtime/india_koppen/graphs/IN_CWA_HUMID_SUBTROPICAL`

These are the first two regional folders. More regional folders can be added
later to cover the rest of India using the same overlay pattern.

## Verified local artifact counts

- `IN_BSH_SEMI_ARID`: 12 indexed papers, 157 Claims, 83 Contexts.
- `IN_CWA_HUMID_SUBTROPICAL`: 12 indexed papers, 168 Claims, 91 Contexts.

The local evaluation matrix is available at:

- `climatekg/runtime/india_koppen/evaluation/india_koppen_4_query_matrix.md`
- `climatekg/runtime/india_koppen/evaluation/india_koppen_4_query_matrix.json`

## Git storage decision

The generated India Koppen runtime tree is about 1.58 GB, including PDFs,
rendered pages, JSON traces, Parquet graph tables, FAISS indexes, and logs.
Those artifacts remain ignored by `.gitignore` because they are generated data
and are too large for ordinary GitHub repository storage.

The source code, prompts, tests, documentation, and this progress note are
tracked in Git. If the regional PDFs or graph artifacts need remote storage,
use Git LFS or an external data artifact store rather than normal Git blobs.
