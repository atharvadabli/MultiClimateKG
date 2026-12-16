# How to evaluate land use and climate evidence in ClimateKG

**Opening question for a presentation**  
If irrigation increases evaporation in one simulated field, can we tell a farmer that the air in an entire district will cool? Check the outcome, the study design and the setting before transferring that finding.

## 1. Reproduce the pilot

From the climatekg-main folder, use the existing Python environment with PyArrow, PyMuPDF (fitz) and the project dependencies. The code reads local files. It does not call a model, change a graph, or download data.

    python -B kg_quality/audit.py --as-of 2026 --window 5 --out kg_quality/results
    python -B kg_quality/test_audit.py

Use a fresh --out directory for a new graph version. The same folder replaces earlier reports. The test uses an in-memory copy of the BSh tables. It checks deliberately broken relationships, missing evidence, missing Facets, duplicate Claims, the date screen and empty denominators.

Open results/summary.json first. Under each region, diagnostics.json identifies failed records and dates. claim_review.json gives each Claim, its scope, listed conditions, passage text and review status. Treat the evidence text as local research material. Keep any redistribution subject to the original paper licences.

## 2. Explain the script in six parts

    FIND all IN_* folders in regions/ and graphs/
    FOR each region
        IF parquet_graph is absent, record no graph and continue
        READ the tables and index the records by ID
        FOR each Claim
            CHECK paper, scope, endpoints, facets and evidence
            SAVE any failure reason with its Claim ID
            LOOK UP a review that matches the current evidence
            GROUP exact repeats within the same paper and scope
        COUNT Contexts without direct details
        COMPARE stored years with available journal checks
        SAVE diagnostics and the review queue
    COMPARE file hashes and possible article identifiers across regions
    WRITE a summary with a separate denominator for each check

1. **Find regions.** A folder describes planned work. It earns no score until a graph exists. Add future graphs at climatekg/runtime/india_koppen/graphs/IN_*/parquet_graph. The same local ID can occur in two regions, so always carry the region with the ID.
2. **Build a lookup.** The program opens Parquet tables without embeddings. It allows shared State IDs only when concept and state agree. BSh has 240 State rows but 235 distinct IDs. Cwa has 234 rows but 221 distinct IDs. Reusing an endpoint can help link papers.
3. **Check one finding at a time.** FROM and TO must resolve to the exact concept and state. SCOPED_TO must point to a Context or Transition owned by the same paper. For a Transition, check both Contexts. Check that listed Facets belong to that paper and agree with CONDITIONED_BY. Compare the Claim citations with the evidence table and SUPPORTED_BY links. Each referenced passage must exist in the same paper and contain text.
4. **Read the evidence.** The script assembles records and scores saved decisions. It cannot infer scientific truth from a valid link. The seven pilot decisions were made by an AI assistant reviewing passages from two deliberately chosen examples, not by independent experts.
5. **Check coverage, dates and duplication.** A gap can reflect an unrecorded detail, a missing study or a regional folder still awaiting a graph. Keep these separate. Never delete a finding because a similar paper exists.
6. **Save and compare.** Go from a count to its record IDs, then to the passage and original PDF. After corrections, rerun with the same parameters. Compare numerators, denominators and changed IDs before interpreting differences.

## 3. Five measures and their limits

|Dimension|What runs now|What a stronger evaluation needs|
|---|---|---|
|Accuracy|Number supported divided by supported + partial + unsupported among decided reviews. Show unclear, pending and stale separately. Also count Claims with resolvable evidence.|Two independent reviewers check the same sampled Claims. Report agreement before adjudication and keep the reasons for disagreements. Report all four verdict counts.|
|Consistency|Claims passing every listed link check divided by all Claims. BSh 157/157, Cwa 168/168.|Review apparent conflicts only within compatible locations, time periods, scales, interventions and outcomes. Distinguish association from cause and null results from missing information.|
|Completeness|Contexts with at least one directly attached Facet divided by all Contexts. BSh 78/83, Cwa 90/91.|Inspect inherited details. Independently list eligible findings in the source papers. Count correctly captured findings divided by that reference list. Assess missing research separately.|
|Timeliness|Paper records with stored years in 2022–2026 and no known conflict divided by all paper records. BSh 2/12, Cwa 1/12. This configurable window describes the year mix only.|Verify every publication date and record the literature search date. Divide recent eligible studies indexed by recent eligible studies found in an independent search. If none are eligible report N/A.|
|Redundancy|Sum of group sizes minus one per matching group, divided by all Claims. Zero extra matches in each region. Also compare PDF hashes and first-page DOI candidates.|Confirm article identity, check alternate versions and synonyms, then count confirmed excess copies. Preserve different spatial settings, seasons, source evidence and independent replications.|

An empty denominator produces null. Each ratio answers a different question. Do not average them. There is no validated national score or regional ranking in this pilot.

### How to review a Claim

Use results/REGION/claim_review.json. Compare the description, FROM and TO, scope, study design, sign, units, season, geographic extent and relation with the passages. Check the original PDF for ambiguous wording or tables. A cited background result belongs to its original study. Record whether the text supports a causal explanation or merely describes a change. Preserve uncertainty and avoid turning simulated effects into observed regional effects.

- **supported** means the cited passages support all material parts for the stated scope.
- **partial** means some parts match but a condition, attribution or causal explanation lacks support.
- **unsupported** means the passages conflict with the Claim or provide no direct evidence.
- **unclear** means the reviewer needs more information. Report this count alongside the rate.

For a new assessment, make a copy of reviews.csv. Use one final row per region and Claim ID. Copy the fingerprint from the queue and enter decision, reason and reviewer. Keep the two original independent review sheets separately. Run with --reviews path/to/adjudicated.csv. A change to the Claim, passages, linked scope or listed Facets makes the old decision stale. A new paper version also needs manual review. The two spot checks in dates.json refer to these specific paper IDs in this snapshot. Revalidate them against the PDF before reusing IDs in another corpus.

### What the pilot found

BSh P000007_CL007 reports a simulated 78% increase in annual evapotranspiration for a single grid cell at full versus zero irrigation. P000007:S12:P0059 supports that comparison. CL009 and CL010 also match. CL008 needs confirmation that TR means total runoff. Cwa P000001_CL001 cites P000001:S07:P0053. The peak rabi maximum changes from 31.7 to 31.4 degrees C. The numbers alone cannot isolate irrigation as the cause. CL002 and CL003 also need attribution checks. The review covers 7 of 325 Claims, leaving 318 pending. No inference about the relative accuracy of the two regions follows.

The BSh P000011 header gives 2023 instead of 2000. Cwa P000002 gives 2022 instead of 1981. Both records need metadata corrections after verification. The screen excludes these known conflicts from the numerator. It does not replace stored dates. No independent literature update search was part of the graph audit.

Exact Claim groups require the same paper, scope, serialized endpoints, relation, evidence role, conditioning IDs, evidence IDs and description after case and whitespace normalization. This misses paraphrases. PDF hashes detect byte identity only. The first non-supplement DOI pattern on page one can be a citation. Confirm the five matches against titles and authors. Never use a shared paper twice as independent national evidence.

## 4. Expansion protocol

For the two existing graphs, a full review of all 325 Claims is preferable if resources allow. Otherwise draw a reproducible random sample within region, paper, study method and relation type. Document sample sizes and random seed. Keep targeted hard cases separate. Report paper-level variation and account for sampling weights if selection probabilities differ. Cluster uncertainty estimates by publication because Claims within a paper are related.

Before adding each of the other five regions, agree on locally relevant questions. For example, compare irrigation with rainfed cultivation for pre-monsoon two-metre air temperature, or forest conversion for monsoon rainfall. Use one row per region, land change, season, spatial scale and weather outcome. Record whether evidence is local, transferred after a context check, absent after a search, or still unassessed. A graph folder does not establish that every paper studied that region.

For each question, save the expected response, retrieved Claim IDs, Context matches, reasons for rejection, mechanism path and cited passages. Check correct refusal when data are insufficient. Check that surface temperature does not substitute for air temperature, and that incompatible wet and dry settings never form one explanation. These are proposed follow-up tests. The audit does not run query synthesis.

## Sources and design choices

- Xue and Zou, [Knowledge Graph Quality Management: A Comprehensive Survey](https://doi.org/10.1109/TKDE.2022.3150080), supplied PDF pp. 3–5, sections 2.2.2 and 2.5.3. The survey supplies the dimensions and distinguishes human, rule-based and hybrid approaches.
- Färber and colleagues, [Linked Data Quality of DBpedia, Freebase, OpenCyc, Wikidata, and YAGO](https://doi.org/10.3233/SW-170275). This motivates selecting checks for the intended use.
- W3C, [SHACL validation reports](https://www.w3.org/TR/shacl/#validation-report). This motivates recording the failed constraint and affected item. ClimateKG uses Python checks on Parquet.
- Local specifications, indexing sections 6.3–6.8 and query sections 27, 31, 36, 46 and 54. The measures, example questions, review procedure and five-year window are proposed adaptations for ClimateKG.
