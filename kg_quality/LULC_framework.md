# ClimateKG evaluation for land-use and land-cover effects

## Start with the decision

A planner asks whether more irrigation would reduce extreme pre-monsoon heat in a rainfed basin. Ask whether the concern is a hot afternoon, humid heat, or the temperature of the land surface. Each calls for a different search, comparison and answer.

The [Xue and Zou survey](https://doi.org/10.1109/TKDE.2022.3150080), sections 2.2.2 and 2.5.3, gives the five dimensions. The following measures are project-specific proposals for checking whether the graph preserves and transfers a conditional scientific finding. They supersede the proxies in the earlier pilot for this purpose. The old technical checks still help locate broken records. No ranking thresholds, retrieval weights or extraction rules change.

## Write down the comparison before searching

For every region and question record the following details. Use the region ID as a namespace for local IDs. Keep the study area, intervention area and affected area separate.

| What must be clear | What to inspect in ClimateKG | Example of a costly mistake |
|---|---|---|
| Baseline, new cover or management, extent and intensity | Transition FROM and TO Contexts, or scoped Claim and study comparison where no Transition exists | Substituting an idealized fully irrigated cell for a small change in irrigated fraction |
| Result or intermediate process | Claim endpoints, description, units and time statistic | Reporting a change in sensible heat flux in watts per square metre as a temperature drop in degrees |
| Setting that could change the effect | Scope, parent Contexts, Facet descriptions, provenance and conditioning_facet_ids | Applying a winter result during the monsoon, or treating a missing soil moisture record as dry soil |
| Mechanism and type of evidence | Each Claim’s relation and evidence_role, study method, supporting text and table headers | Using an association between stations as proof of the effect of converting one field |
| Spatial support | Footprint, receiving area, patch or terrain geometry, weather data at the relevant time and scale | Converting an impact reported for a region into a parcel-level planting direction |
| Time support | Map dates, control and treatment periods, meteorological forcing, season, management phase, dates of site data and literature search | Using the publication year as the year that land cover changed |

Trace each answer sentence through the saved query report to its path, Claim, scoped Context or Transition, material Facets, Paper and smallest sufficient SourceBlocks. Check each link against the source before joining findings. Keep the scientific result separate from the judgment about transfer. A correct finding can be inapplicable at the requested site.

## 1. Accuracy of a conditional land effect

**Question.** Would another reader recover the same result under the same comparison from the cited text?

**Count.** Fully supported Claims divided by all Claims selected before review. Preserve separate partial, unsupported and unresolved counts. A missing review cannot earn a pass. Report the number actually reviewed. The earlier audit used a decided-case denominator for the initial pilot. Do not pool those scores with this measure.

**Pass rule.** The evidence supports all material parts of the Claim. Check cover or management before and after, counterfactual, affected variable and height or depth, sign, magnitude including bounds, units, statistic, period, location, scale, evidence type and uncertainty. Keep a qualitative finding qualitative. A false causal upgrade or an outcome substitution fails even when every ID resolves. A missing qualification that limits interpretation makes a finding partial. Missing information that prevents judgment stays unresolved. Report support for the answer separately from support for the stored Claim.

**Worked check.** Cwa P000002 T001 and T002 start at the same no-irrigation Context C004. C006 uses model-estimated irrigation and C005 uses census-based amounts. S01:P0018 reports 2.07°C and 0.42°C of land surface cooling respectively. CL003 compares those estimates. Its 1.65°C difference is neither an extra intervention nor an air temperature estimate. T004 concerns extreme heat. In S01:P0024, CL005 gives a fall of less than 1°C in the 95th percentile of daily maximum temperature. CL006 gives a 0.22°C increase in the wet-bulb measure. Do not import the larger numbers attributed to earlier papers.

## 2. Consistency of effect direction and mechanism

**Question.** When a result changes sign or strength, does the graph keep the deciding condition attached to the correct effect?

**Count.** Pairs with a recoverable distinction, or a correctly preserved unresolved disagreement, divided by the preselected contrast pairs. Also audit multi-Claim answers separately. Count paths with every adjacent step supported and compatible out of reviewed paths. A one-Claim answer cannot demonstrate multi-step coherence.

**Rule.** First match the land comparison, endpoint and statistic. Then compare dates, water limitation, season, background circulation, scale and receiving area. Different outcomes or regimes can legitimately give different signs. Identical settings with differing results require both sources and an explicit disagreement. A missing deciding condition calls for review. For path use, apply the project Context gate before path construction, retain separate coverage and similarity values, verify the connecting State and require evidence for every step. No invented bridge from evaporation to rainfall. Group findings by setting when the question supplies none.

**Worked check.** In Cwa P000010, CL001 and CL002 both use C005 and the same starting State. The ending States disagree on September rainfall. Neither Claim has explicit conditioning IDs. The passages distinguish Odisha and Chhattisgarh from Bihar, Jharkhand and eastern Uttar Pradesh. The receiving areas remain too broad in the Claims for a site decision. S03:P0042 also distinguishes mean and median and uses inconsistent region numbering. Verify Figure 4 before local use. Keep both Claims. The review flags ambiguous transfer rather than a physical contradiction.

## 3. Completeness for the land decision

**Question.** Did the graph preserve all the eligible contrasts a person needs to answer the question, including null and opposite results?

**Count.** Distinct reference findings with a matching Claim and provenance divided by all eligible findings independently listed from the source. Define each reference unit as a land comparison × outcome × setting × period × spatial support. Count each once. The current exercise selected examples after looking at the graph and is a demonstration only.

**Three gap types.** If the source reports a result but the graph omits it, flag extraction. If a Claim exists but retrieval misses it, flag retrieval. If the study never measured it, mark evidence unavailable for that question. Only a documented search can establish a wider literature gap. Review required conditions across the whole scope, including inherited Facets, before recording a missing condition. For each study also list the decision-critical conditions supplied by the source and count how many the graph retains. A single Facet on a Context cannot establish that.

**Worked check.** BSh P000003:S17:P0144 has four seasonal station contrasts. CL009 to CL012 preserve them. In Cwa P000002:S01:P0029 the satellite analysis reports an insignificant test for evapotranspiration and land surface temperature in Uttar Pradesh and Bihar, but a significant test in Punjab and Haryana. CL008 captures the first. CL007 concerns aerosols. No separate Claim in the eight reviewed captures the second result. Significance by itself establishes neither a cooling magnitude nor physical causation. Check eligibility and context separation before adding anything.

## 4. Timeliness of evidence for a target period

**Question.** Is the graph up to date for this intervention, period and location? A study may be valid for a past question and insufficient for a current recommendation.

**Count.** Proposed present-day applications with both verified temporal fit and a documented current evidence search divided by all proposed present-day applications tested. Report unassessed if none were tested. Keep two diagnostics alongside it. Record whether the graph preserves the dates and phases in the source. Separately measure the fraction of eligible new or revised studies indexed since the previous dated search. A zero denominator gives no rate.

**Rule.** Compare dated local cover, extent, irrigation source and water access, seasonal climate and relevant landscape changes with the study period. For a historical question use contemporaneous data. For a current question record the latest checked local data version and search date. Refresh after management or cover changes, revisions to crucial data, or a relevant study correction. If current data are absent, report the historical result and leave current transfer open.

**Worked check.** BSh P000003 F012, F014, CL013 and CL008 distinguish rapid expansion in 1960–1990 from stability in 1990–2005. S00:P0004 and S12:P0105 support the distinction. The first period had an irrigation-related downward trend in sensible heat flux. The later trend was not significant. Both periods are visible. No present-day transfer rate follows from them.

## 5. Redundancy of scientific support

**Question.** How many times does one experiment contribute to the apparent evidence for a particular result?

**Count.** Within one question, sum the extra occurrences in each confirmed equivalent estimate group and divide by the total number of candidate contributions. A group of three copies contributes two extras. Show unresolved groups separately. Also report independent study or experiment counts. Two distinct outcomes in one experiment are two findings and one experiment.

**Rule.** Identify publication and data lineage first. Compare treatment, control, experiment, time, receiving footprint, statistic and estimate. Confirm candidates in the text. Do not collapse independent replications, different treatment levels, opposite regimes, or several seasons from one table. Retain all provenance. Two different IDs can repeat one result, while two identical file titles can describe different versions.

**Worked check.** BSh P000003_CL007 and CL013 share S00:P0004 and S12:P0105 and the same irrigation-related estimate of 3.4–5.0 W/m² per decade in 1960–1990. Their scope and relation labels differ. Count the irrigation estimate once, retain the aerosol comparison, and review the strength of attribution. Cwa P000002_CL005 and CL006 share a passage but describe distinct heat outcomes. The five cross-region DOI matches in results/summary.json remain candidates until study identity is verified.

## Check local advice separately

Use one test question at a time. Change just one condition and define the expected behavior before running it. These are proposed tests unless identified as saved evidence.

| Keep fixed | Change only this | Expected response |
|---|---|---|
| Pre-monsoon Indo-Gangetic Plain, census-based irrigation | Dry versus humid heat | Change the reported outcome and sign. Never infer overall heat safety. |
| Basin and station comparison | March–May versus December–February | Preserve the nonsignificant trend versus winter cooling. Keep both associative. |
| September interlinking experiment | Receiving location known versus unspecified | Use region-specific evidence where possible. Otherwise explain the different effects. |
| Urban simulation baseline | Built-up versus irrigated conversion | Keep the destination cover and associated sign attached to each scenario. |
| Same land conversion and desired rain increase | Local patch versus remote moisture source | Check patch size and edge geometry for a patch effect. Require transport or recycling evidence for a remote moisture source. A prevailing wind alone cannot locate a source area. |
| Same tree planting choice | Windward versus leeward slope | Require terrain orientation and circulation for that time. For a local advection case use the study’s distance and wind conditions. Omit compass advice without local geometry. |

For BSh BQ01, the saved answer cites CL011 twice. Its final sentence uses +0.06°C per decade to argue that irrigation attenuates warming. The table marks this irrigated trend as nonsignificant, and the Claim is associative. A safer wording is “During June–August, the irrigated stations showed a small positive trend that was not statistically significant. The comparison alone cannot establish how irrigation changed warming.” The evidence of repetition does not by itself show a ranking error.

## Reproduction and boundaries

Run from the project folder with Python and PyArrow.

    python -B kg_quality/lulc_review.py

The reviewed cases are in lulc_cases.json. Each row records the region, paper, reference passages, expected finding, linked Claims, decision and reason. The script reads Parquet, checks a fingerprint over all Claims, Contexts, Transitions, Facets and relevant text in the reviewed paper, and counts decisions for unchanged records. It writes results/lulc_review.json with the actual source text and scopes. Changed cases receive review_again. A missing required reference passage raises an error. A graph with no reviewed cases receives no score. The script does not automatically assess meaning, establish site conditions or search for new papers. It checks that earlier judgments still refer to the same content. The previous audit.py remains the separate structural check.

For future regions, first define relevant comparisons and independent reference findings from the local literature. Have two reviewers label evidence independently, preserve disagreements and adjudicate them with source IDs. Register the reviewed cases under the new region and compute fingerprints only after checking the records. Do not carry decisions between folders by paper ID. Keep the five results separate for each comparison, outcome and setting. Do not rank regions using these selected examples.

Project basis: land_atmosphere_kg_problem_statement.md sections 1–4 and 7–10, indexing specification sections 6.3–6.8, query specification sections 27, 31, 34–37, 46 and 54. The pilot reads the BSh and Cwa Parquet graphs and the BSh 20261019 matrix BQ01 query report.
