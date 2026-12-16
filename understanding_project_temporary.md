# Understanding the ClimateKG Project

## Project in one sentence

ClimateKG is a scientific GraphRAG system that retrieves land-atmosphere evidence under matching environmental conditions and produces answers that can be traced back to exact source text.

## Inspiration: Local-to-Global GraphRAG

The project was inspired by the following general pipeline:

```text
Source Documents
  → Text Chunks
  → Entities and Relationships
  → Knowledge Graph
  → Graph Communities
  → Community Summaries
  → Community Answers
  → Global Answer
```

The original approach builds a graph, detects communities, summarizes those communities, and combines the summaries into an answer.

## ClimateKG pipeline

```text
PDF Papers
  → Nemotron PDF Parsing
  → Cleaned Text
  → SourceBlocks
  → Scientific Context Mapping
  → Facets, Transitions, and Claims
  → State Canonicalization
  → Provenance-Aware Knowledge Graph
  → Query Parsing and Context Enrichment
  → Context and Facet Retrieval
  → Claim Gating
  → Compatible Mechanism Paths
  → Evidence Retrieval
  → Grounded Referenced Answer
```

## Definitions of the pipeline terms

### Source Document

The original scientific paper, normally supplied as a PDF.

It is preserved as the primary source and assigned a stable paper ID, such as `P000001`.

### PDF Parsing

The process of converting PDF pages into structured text while retaining page layout, tables, figures, and page locations.

ClimateKG uses NVIDIA Nemotron Parse v1.2 for this stage.

### Cleaned Text

The parsed text after removing PDF noise such as repeated headers, footers, page artefacts, and malformed formatting.

Scientific content, section boundaries, tables, captions, and page markers are preserved.

### SourceBlock

A stable, traceable text unit created from the cleaned paper.

SourceBlocks are the project’s equivalent of text chunks, but they also preserve exact provenance. A 
SourceBlock ID may look like:

```text
P000001:S07:P0053
```

Every important scientific object must point to the SourceBlocks that support it.

### Context

The complete scientific situation in which a finding was observed, measured, or simulated.

A Context answers:

```text
Where?
When?
Under what environmental conditions?
Which land-use or land-cover setting?
Which experiment, observation, or model setup?
```

Example:

```text
Northwestern India, during the rabi season, comparing pre- and post-Green Revolution irrigation conditions.
```

A Context is not just a location. It may include season, climate, land surface, time period, spatial scale, model setup, and experimental treatment.

### Context Variable

A property that describes a Context, such as soil moisture, irrigation status, season, background wind, land cover, or atmospheric layer.

### Facet

A scientifically important feature of a Context that helps describe or compare it.

Examples include:

- irrigation intensity
- rabi growing season
- northwestern India
- background wind speed
- patch size
- soil moisture condition

Facets are used during context matching and retrieval.

### Transition

A defined change from one Context to another.

Examples include:

```text
non-irrigated land → irrigated cropland
pre-Green Revolution → post-Green Revolution
forest → cropland
wet soil → dry soil
```

Transitions describe the intervention or comparison that produced a scientific response.

### Claim

One evidence-supported scientific finding.

A Claim answers:

```text
What changed?
What was the direction of change?
How large was the change?
Under which Context?
What evidence supports it?
```

Example:

```text
During the rabi season in northwestern India, irrigation expansion reduced the diurnal temperature range from 16°C to 15.8°C.
```

Each Claim retains its relation type, such as causal or associative, and its exact supporting SourceBlock IDs.

### State

A canonical scientific concept used to connect Claims in the graph.

Examples include:

- irrigated cropland
- increased evapotranspiration
- reduced sensible heat flux
- lower near-surface temperature
- decreased diurnal temperature range

States improve graph connectivity while the detailed scientific qualifications remain in the Context and Claim descriptions.

### Provenance

The chain showing where an answer came from.

```text
Answer statement
  → Claim
  → Context
  → Paper
  → SourceBlock
```

This allows every substantive answer to be audited against the original evidence.

### Knowledge Graph

A structured graph containing papers, Contexts, Facets, Transitions, Claims, States, and SourceBlocks connected by typed relationships.

Unlike a generic entity graph, ClimateKG records the conditions under which a Claim applies.

### Graph Community

In standard Local-to-Global GraphRAG, a graph community is a densely connected group of graph nodes that can be summarized together.

ClimateKG does not use generic community detection as its main scientific reasoning unit. It uses Context compatibility and mechanism paths instead.

### Context Gating

The process of checking whether a literature Context is compatible with the user’s Context before using its Claims.

The system checks factors such as:

- climate and environmental conditions
- land-use intervention
- season and timing
- spatial configuration
- scale and geometry
- available versus missing information

Missing information is not automatically treated as a mismatch.

### Claim Gating

The process of deciding whether a retrieved Claim can be applied to the user’s query after Context matching.

Claims are ranking and applicability signals, not guaranteed probabilities of truth for the user’s location.

### Mechanism Path

A sequence of compatible Claims that explains how an intervention may lead to an outcome.

Example:

```text
Irrigation expansion
  → increased evapotranspiration
  → increased latent heat flux
  → reduced sensible heating
  → lower near-surface temperature
```

Claims from environmentally incompatible Contexts must not be combined into one mechanism path.

### Evidence Retrieval

The process of selecting the smallest sufficient set of SourceBlocks that directly support the Claims used in the answer.

The system preserves exact evidence IDs rather than citing every block shown to the model.

### Grounded Answer

An answer generated only from retrieved Claims, compatible Contexts, mechanism paths, and supporting SourceBlocks.

The answer may report a supported result, a conditional result, conflicting findings, insufficient data, or a justified abstention.

## What changed from Local-to-Global GraphRAG?

| Local-to-Global GraphRAG | ClimateKG adaptation |
|---|---|
| Source documents | Scientific PDF papers with preserved parser artifacts |
| Text chunks | Stable SourceBlocks with exact provenance |
| Generic entities | Contexts, Facets, Transitions, Claims, and States |
| Domain summarization | Schema-validated scientific extraction |
| Knowledge graph | Typed, provenance-aware scientific graph |
| Graph communities | Context compatibility and mechanism paths |
| Community summaries | Context-gated Claim and evidence packages |
| Community answers | Query-focused, evidence-grounded synthesis |
| Global answer | Conditional answer with citations and limitations |

## Indexing-time pipeline

```text
PDF
  → Nemotron parsing
  → cleaning
  → SourceBlocks
  → paper mapping
  → Contexts and Transitions
  → Facets
  → Claims
  → Context reconciliation
  → paper consolidation
  → canonical States
  → embeddings
  → Neo4j / graph artifacts
```

## Query-time pipeline

```text
User question
  → query parsing
  → query Context and Facet enrichment
  → query embeddings
  → Context similarity
  → Facet similarity
  → intervention and spatial checks
  → Claim gating
  → mechanism-path search
  → SourceBlock evidence retrieval
  → grounded answer synthesis
```

## Simple example

### Context

```text
Northwestern India, rabi season, pre- versus post-Green Revolution, widespread irrigation adoption.
```

### Claim

```text
The mean diurnal temperature range decreased from 16°C to 15.8°C after irrigation expansion.
```

### Evidence

```text
P000001:S07:P0051
P000001:S07:P0053
```

### Query-time interpretation

The system may use this Claim for a similar irrigated northwestern Indian context, but it should not automatically treat it as an exact prediction for a local watershed unless the required local geometry, season, land-use history, and environmental conditions are available and compatible.

## Main idea for a presentation

```text
Local-to-Global GraphRAG summarizes graph communities.

ClimateKG reasons over scientific Contexts and evidence-backed Claims,
while preserving the conditions and source blocks that make each finding valid.
```
