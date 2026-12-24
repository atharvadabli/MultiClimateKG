# ClimateKG explained simply | Guide 1

**What happens to an answer when we change the papers the system can read?**

Imagine giving three students the same question. One gets seven papers about land and water. One gets five about air and rain. The third gets all twelve. We check which student has the evidence, which one finds it and which one explains it correctly.

We did this with three knowledge graphs (KGs). **The graph with all twelve papers missed a winter temperature result that the smaller graph found.** We traced the mistake to the step that chooses evidence for the final answer.

[Paper groups](#1-how-we-grouped-the-papers) · [Actual results](#2-what-happened-when-we-asked-questions) · [Claude review](#4-how-we-will-test-claude) · [Work left](#5-what-is-done-and-what-is-left)

## 1. How we grouped the papers

A **paper** is a study. A **claim** is one finding from that study. A **SourceBlock** is the passage we can read to check that finding. The graph connects these records so we can follow an answer back to the paper.

We started with two existing collections. BSh means hot semi-arid and Cwa means humid subtropical. Each has 12 papers. Five publications appear in both, giving us 19 distinct publications by our current matching.

**We sorted the same papers three different ways.** Each split asks a different question. A paper belongs to only one side of a given split. It can appear again in a different experiment.

### Split 1. Land and water versus air and rain

**Why?** We want to see which questions need land studies, which need atmospheric studies and which need both. We kept the region fixed and grouped whole papers by their main scientific focus. We chose the groups by reading the extracted findings. No clustering model assigned the labels.

```mermaid
flowchart TD
    P["BSh collection · 12 papers"] --> X["X · Land and water · 7 papers"]
    P --> Y["X prime · Air and rain · 5 papers"]
    P --> F["Reference · All 12 papers"]
    X --> Q["Ask the same 15 questions"]
    Y --> Q
    F --> Q
    Q --> R["Compare 45 answers with the evidence"]
```

In your guide's terms, X and X' together contain every paper in P. They share no paper within this split. They can still discuss the same variable. For example, paper 03 includes station temperatures as well as water balance. We kept the whole paper in Land and water.

**Click a group to open its actual folder.** Each folder contains a short README and papers.csv. The PDFs stay in the local collection. The numbers below are short IDs. In BSh, 03 means P000003. Cwa has its own numbering.

| Easy name | Exact folder | BSh papers | Cwa papers |
|---|---|---|---|
| Land and water | `surface_water_energy_and_vegetation` | [01, 02, 03, 06, 07, 11, 12](knowledge_evaluation/BSH/surface_water_energy_and_vegetation/) | [04, 05, 06, 07, 11, 12](knowledge_evaluation/CWA/surface_water_energy_and_vegetation/) |
| Air and rain | `air_temperature_and_monsoon` | [04, 05, 08, 09, 10](knowledge_evaluation/BSH/air_temperature_and_monsoon/) | [01, 02, 03, 08, 09, 10](knowledge_evaluation/CWA/air_temperature_and_monsoon/) |
| All papers | `all_papers` | [All 12](knowledge_evaluation/BSH/all_papers/) | [All 12](knowledge_evaluation/CWA/all_papers/) |
| In both regions | `shared_publications` | [05, 06, 07, 09, 10](knowledge_evaluation/BSH/shared_publications/) | [05, 06, 07, 08, 09](knowledge_evaluation/CWA/shared_publications/) |
| Only in this collection | `region_exclusive` | [01, 02, 03, 04, 08, 11, 12](knowledge_evaluation/BSH/region_exclusive/) | [01, 02, 03, 04, 10, 11, 12](knowledge_evaluation/CWA/region_exclusive/) |
| Hidden papers | `withheld_station_basin_and_monsoon_studies` | [03, 07, 09](knowledge_evaluation/BSH/withheld_station_basin_and_monsoon_studies/) | BSh only |
| Papers Claude can see | `without_station_basin_and_monsoon_studies` | [01, 02, 04, 05, 06, 08, 10, 11, 12](knowledge_evaluation/BSH/without_station_basin_and_monsoon_studies/) | BSh only |

The first three rows belong to Split 1, the next two to Split 2 and the last two to Split 3. The full collection is the reference for every split.

<details>
<summary>Open the paper list to see why each paper is in its group</summary>

**BSH**

| Paper | Group | Main subject | Findings |
|---|---|---|---:|
| P000001 | Land and water | Indira Gandhi Canal and vegetation expansion | 9 |
| P000002 | Land and water | Deccan tower measurements of surface exchange | 2 |
| P000003 | Land and water | Krishna water balance and seasonal station temperature | 15 |
| P000006 | Land and water | Agricultural conversion and seasonal moisture flux | 17 |
| P000007 | Land and water | Irrigated basin water balance and land surface cooling | 10 |
| P000011 | Land and water | Seasonal cropland greening | 15 |
| P000012 | Land and water | Rajasthan vegetation and hydroclimate | 16 |
| P000004 | Air and rain | Land cover effects on temperature and rain | 12 |
| P000005 | Air and rain | Rainfed and irrigated land conversion and atmospheric response | 17 |
| P000008 | Air and rain | Regional air temperature contrasts under land cover change | 12 |
| P000009 | Air and rain | Irrigation and monsoon circulation | 18 |
| P000010 | Air and rain | Paddy management and monsoon rainfall shifts | 14 |

**CWA**

| Paper | Group | Main subject | Findings |
|---|---|---|---:|
| P000004 | Land and water | Antecedent soil moisture and monsoon onset | 22 |
| P000005 | Land and water | Rainfed and irrigated surface energy exchange | 18 |
| P000006 | Land and water | Agricultural conversion and moisture flux | 17 |
| P000007 | Land and water | Basin water balance and land surface cooling | 3 |
| P000011 | Land and water | Wetland conversion and surface heat flux | 14 |
| P000012 | Land and water | Eastern India surface temperature trends | 6 |
| P000001 | Air and rain | Green Revolution and growing season air temperature | 16 |
| P000002 | Air and rain | Census irrigation and premonsoon heat stress | 8 |
| P000003 | Air and rain | Irrigation and moist heat extremes | 17 |
| P000008 | Air and rain | Irrigation and monsoon circulation | 17 |
| P000009 | Air and rain | Paddy management and monsoon rainfall shifts | 17 |
| P000010 | Air and rain | River interlinking and rainfall redistribution | 13 |


</details>

### Split 2. Shared papers versus papers in only one collection

**Why?** The same study can cover several climates. We want to know what the seven other papers add in each region.

```text
BSh only          In both collections          Cwa only
7 papers     +    5 papers          +          7 papers    = 19 papers
```

The five shared papers have 76 extracted findings in BSh and 72 in Cwa. We need to check why the extractions differ before drawing conclusions about climate. A paper being in only one folder does not prove it applies only to that climate. [See the matching paper IDs](knowledge_evaluation/CWA/README.md#matched-publications).

### Split 3. Hide three studies and try to find them again

**Why?** If we know what we removed, we can check whether Claude discovers the gaps independently. We started again with all 12 BSh papers.

| Hidden paper | Evidence we want to recover |
|---|---|
| 03 | Winter temperature trends at irrigated and unirrigated stations |
| 07 | Changes in land surface temperature across river basins |
| 09 | Changes in winds at the 925 hPa pressure level |

Nine papers remain. Some still mention irrigation and cooling. The test is whether they support these specific questions. See [the recovery plan](knowledge_evaluation/independent_review/README.md).

## 2. What happened when we asked questions?

We wrote 15 questions per region. Three target each of five cases. The cases are land evidence, air evidence, evidence either group can supply, comparisons needing both groups, and questions outside the available evidence.

**Read one row across.** Each cell links to the actual BSh answer. For example, **All to None** means the graph held every selected finding, but the answer cited none of them. The first word shows how much of our chosen evidence was in that graph. The second shows how much the answer generator listed as support. All means every requirement had at least one matching finding. Some means part of the evidence was present. None means no selected finding matched. A check question tests whether the system knows when to stop.

| BSh question in simple words | Land and water | Air and rain | All papers |
|---|---|---|---|
| Winter station temperatures | [All to All](knowledge_evaluation/BSH/surface_water_energy_and_vegetation/answers/winter_stations.md) | [None to None](knowledge_evaluation/BSH/air_temperature_and_monsoon/answers/winter_stations.md) | [All to None](knowledge_evaluation/BSH/all_papers/answers/winter_stations.md) |
| River basin surface cooling | [All to None](knowledge_evaluation/BSH/surface_water_energy_and_vegetation/answers/basin_skin_temperature.md) | [None to None](knowledge_evaluation/BSH/air_temperature_and_monsoon/answers/basin_skin_temperature.md) | [All to None](knowledge_evaluation/BSH/all_papers/answers/basin_skin_temperature.md) |
| Dry season water vapour | [All to All](knowledge_evaluation/BSH/surface_water_energy_and_vegetation/answers/rabi_vapour.md) | [None to None](knowledge_evaluation/BSH/air_temperature_and_monsoon/answers/rabi_vapour.md) | [All to All](knowledge_evaluation/BSH/all_papers/answers/rabi_vapour.md) |
| Low-level winds | [None to None](knowledge_evaluation/BSH/surface_water_energy_and_vegetation/answers/low_level_wind.md) | [All to None](knowledge_evaluation/BSH/air_temperature_and_monsoon/answers/low_level_wind.md) | [All to None](knowledge_evaluation/BSH/all_papers/answers/low_level_wind.md) |
| September rainfall shift | [None to None](knowledge_evaluation/BSH/surface_water_energy_and_vegetation/answers/withdrawal_rain.md) | [All to All](knowledge_evaluation/BSH/air_temperature_and_monsoon/answers/withdrawal_rain.md) | [All to All](knowledge_evaluation/BSH/all_papers/answers/withdrawal_rain.md) |
| Eastern and northwestern air temperatures | [None to None](knowledge_evaluation/BSH/surface_water_energy_and_vegetation/answers/regional_contrast.md) | [All to All](knowledge_evaluation/BSH/air_temperature_and_monsoon/answers/regional_contrast.md) | [All to All](knowledge_evaluation/BSH/all_papers/answers/regional_contrast.md) |
| Water loss from soil and plants | [All to All](knowledge_evaluation/BSH/surface_water_energy_and_vegetation/answers/evaporation.md) | [All to All](knowledge_evaluation/BSH/air_temperature_and_monsoon/answers/evaporation.md) | [All to All](knowledge_evaluation/BSH/all_papers/answers/evaporation.md) |
| Any cooling evidence | [All to All](knowledge_evaluation/BSH/surface_water_energy_and_vegetation/answers/temperature.md) | [All to All](knowledge_evaluation/BSH/air_temperature_and_monsoon/answers/temperature.md) | [All to All](knowledge_evaluation/BSH/all_papers/answers/temperature.md) |
| Seasonal differences | [All to None](knowledge_evaluation/BSH/surface_water_energy_and_vegetation/answers/seasonality.md) | [All to None](knowledge_evaluation/BSH/air_temperature_and_monsoon/answers/seasonality.md) | [All to None](knowledge_evaluation/BSH/all_papers/answers/seasonality.md) |
| Compare two temperature measures | [Some to Some](knowledge_evaluation/BSH/surface_water_energy_and_vegetation/answers/two_temperatures.md) | [Some to Some](knowledge_evaluation/BSH/air_temperature_and_monsoon/answers/two_temperatures.md) | [All to All](knowledge_evaluation/BSH/all_papers/answers/two_temperatures.md) |
| Compare water loss and wind | [Some to None](knowledge_evaluation/BSH/surface_water_energy_and_vegetation/answers/water_and_wind.md) | [Some to None](knowledge_evaluation/BSH/air_temperature_and_monsoon/answers/water_and_wind.md) | [All to None](knowledge_evaluation/BSH/all_papers/answers/water_and_wind.md) |
| Compare winter trends and rainfall | [Some to Some](knowledge_evaluation/BSH/surface_water_energy_and_vegetation/answers/winter_and_rain.md) | [Some to Some](knowledge_evaluation/BSH/air_temperature_and_monsoon/answers/winter_and_rain.md) | [All to All](knowledge_evaluation/BSH/all_papers/answers/winter_and_rain.md) |
| Offshore turbines and fog | [Check](knowledge_evaluation/BSH/surface_water_energy_and_vegetation/answers/turbines.md) | [Check](knowledge_evaluation/BSH/air_temperature_and_monsoon/answers/turbines.md) | [Check](knowledge_evaluation/BSH/all_papers/answers/turbines.md) |
| Ski resorts and snow | [Check](knowledge_evaluation/BSH/surface_water_energy_and_vegetation/answers/snow.md) | [Check](knowledge_evaluation/BSH/air_temperature_and_monsoon/answers/snow.md) | [Check](knowledge_evaluation/BSH/all_papers/answers/snow.md) |
| Exact rainfall in 2040 | [Check](knowledge_evaluation/BSH/surface_water_energy_and_vegetation/answers/precision.md) | [Check](knowledge_evaluation/BSH/air_temperature_and_monsoon/answers/precision.md) | [Check](knowledge_evaluation/BSH/all_papers/answers/precision.md) |

Out of 12 evidence questions, each smaller graph contained all selected evidence for six. Each used all selected evidence in four. The full graph contained all selected evidence for twelve and used it in seven. The other three questions test whether the system declines unsupported requests.

**These counts measure evidence use.** They do not tell us how many answers are scientifically correct. We chose the reference findings from these graphs. Other valid findings may exist. We still need to check the answers against the papers.

[Exact questions](knowledge_evaluation/BSH/questions.csv) · [Evidence key](knowledge_evaluation/BSH/coverage.csv) · [All 157 BSh findings](knowledge_evaluation/BSH/scientific_relationships.csv) · [All 168 Cwa findings](knowledge_evaluation/CWA/scientific_relationships.csv)

## 3. One question that explains the whole project

**How did winter maximum air temperatures change at irrigated and unirrigated stations in the Krishna basin?**

Paper 03 reports a fall of 0.19 °C per decade at irrigated stations and a small rise of 0.07 °C per decade at unirrigated stations. One station strongly influenced the fall. The station record covers 1952-1997.

```mermaid
flowchart TD
    A["Is the station study in the graph?"] -->|No| B["Air and rain correctly says it lacks evidence"]
    A -->|Yes| C["Where did the useful evidence path rank?"]
    C --> D["Land and water · 8th"]
    C --> E["All papers · 19th"]
    D --> F["Inside the first 16 paths"]
    E --> G["Outside the first 16 paths"]
    F --> H["Correct numbers but wrong years"]
    G --> I["Answer says evidence is missing"]
```

The system first ranks findings, then ranks paths that connect findings. The useful finding ranked third in the full graph, but its path ranked nineteenth. Only the first 16 paths went to the answer writer. **We already owned the right paper.** Buying or collecting another copy would not fix this failure.

The smaller graph answered with the right numbers but used 1960-1990, the period of irrigation expansion. That is why we check the original passage even when the answer cites the expected paper.

[See the evidence trail](knowledge_evaluation/claim_trace.csv) · [Read the scientific review and four publication year discrepancies](knowledge_evaluation/scientific_review.md)

## 4. How we will test Claude

The [schema](kg_review_bsh/kg_schema.md) is a reading guide to the graph. It explains seven record types and eleven kinds of links. For example, a Claim points to a SourceBlock, and that passage points to a Paper. Some links are optional.

1. **Check the structure.** Can each link connect those record types? Python already checks link endpoints and key evidence rules. Claude will review the same structure.
2. **Check the science.** Does the passage support the number, direction, place and time in the finding?
3. **Find gaps.** Give Claude only the schema and nine retained studies. Save its findings before showing any candidate papers.
4. **Find papers.** Give Claude eight possible papers to rank. Check whether it recommends the hidden papers or other valid sources. Verify each suggestion against the full paper.
5. **Test improvement.** Add verified papers and repeat the same questions. Compare against adding the same number of papers at random.

**Why use random choices?** Adding any useful paper might help. We want to know whether choosing papers for a particular gap helps more. We counted evidence for all 792 BSh and 924 Cwa first-group choices of the same sizes. We did not run the language model on every choice.

In the separate BSh recovery test, nine papers cover four of the twelve evidence questions. Putting back paper 03 alone raises that to six, paper 07 to eight, or paper 09 to seven. A random pick from those three averages seven. These are evidence counts calculated before Claude makes any recommendation.

## 5. What is done and what is left?

| Work | Status at this update | Why it matters |
|---|---|---|
| Build paper groups | 7 BSh and 5 Cwa graph versions built locally | Each group has its own search index. We reused earlier extraction and concept names. |
| Check graph structure | Selected checks passed on all 12 versions | A valid link can still carry a wrong scientific finding. |
| Run BSh questions | 45 answers saved and linked above | We can compare the same question across three graphs. |
| Check answer quality | Winter example reviewed. Full review pending | We need to check numbers, conditions, citations and unsupported conclusions. |
| Repeat in Cwa | 15 questions prepared and local run started | We will see whether the same problems appear in a second region. |
| Independent Claude review | Input files prepared. Login expired | No Claude findings or rankings are available yet. |
| Add verified papers and repeat | Pending | This tests whether the answers actually improve. |
| Repeat from original PDFs through Neo4j | Pending | The current results start from existing graph files. The earlier Docker check found the engine unavailable. |

**What to tell your guide.** We split the papers by scientific focus, checked which publications the two regions share, and hid three studies for an independent review. In our first detailed comparison, the larger graph had the right paper but dropped its evidence before writing the answer. We now know to check where evidence was lost before recommending new papers.

[Technical instructions](knowledge_evaluation/README.md) · [Cwa questions](knowledge_evaluation/CWA/questions.csv) · [BSh results table](knowledge_evaluation/live_runs.csv)

---

Guide series. This is `smjh1.md`. Future simple English or Hinglish explanations continue with `smjh2.md`, `smjh3.md` and so on. Keep earlier guides for comparison.
