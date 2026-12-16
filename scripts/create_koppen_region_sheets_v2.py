"""Create two additional India Köppen evaluation sheets."""

from __future__ import annotations

import argparse
import json
from pathlib import Path


ROWS = [
    "Provide Complete Data + watershed L answerable -> Good Response",
    "Provide Complete Data + watershed L cannot be answered -> No Response",
    "Provide Complete Data + watershed L' cannot be answered -> No Response",
    "Provide Complete Data + watershed L' answerable via reasoning -> Good Response with reasoning",
    "Provide Incomplete Data + watershed L needs missing data -> Data Insufficient",
    "Provide Incomplete Data + watershed L cannot be answered -> No Response",
    "Provide Incomplete Data + watershed L' cannot be answered -> No Response",
    "Provide Incomplete Data + watershed L' needs missing data for reasoning -> Data Insufficient Reasoning",
]


def make_query(region: str, n: int, label: str, area: str, condition: str, test: str, variable: str, question: str, expected: str) -> dict:
    return {"query_id": f"{region}_MATRIX_{n:03d}_{label}", "data_condition": condition, "study_area_case": area, "matrix_row": ROWS[n - 1], "tests": test, "persona": "regional climate analyst", "target_climate_variable": variable, "query": question, "expected_behavior": expected}


def build(region: str, display: str, classification: str, area: str, adjective: str) -> dict:
    q = [
        make_query(region, 1, "COMPLETE_L_TEMPERATURE", area, "Provide Complete Data", "Retrieval", "temperature", f"How could irrigation or vegetation change affect local air temperature in this {adjective} watershed during the hot pre-monsoon season? Provide land-cover, irrigation, season, and local climate data.", "Good Response. Use only indexed evidence, retain the season and land-transition qualifiers, explain the supported mechanism, and do not invent an exact local temperature value."),
        make_query(region, 2, "COMPLETE_L_WIND_OUT_OF_SCOPE", area, "Provide Complete Data", "out of scope", "wind", f"What exact hourly 10 m wind speed will occur at each field in this {adjective} watershed next Tuesday?", "No Response / abstention. Land-cover context cannot provide an exact future hourly wind forecast; identify the operational forecast or observations required."),
        make_query(region, 3, "COMPLETE_L_PRIME_PRECIP_OUT_OF_SCOPE", area, "Provide Complete Data", "out of scope", "precipitation", f"What exact monthly rainfall will every village in this {adjective} region receive in July 2045 after a land-management change?", "No Response / abstention. Historical or regional evidence cannot supply an exact future village-level rainfall value without forecast or climate-model data."),
        make_query(region, 4, "COMPLETE_L_PRIME_PRECIP_REASONING", area, "Provide Complete Data", "Reasoning", "precipitation", f"Compare a drier and a wetter subregion within this {adjective} class after irrigation expansion. What precipitation responses should be considered, and what mechanisms condition transferability?", "Good Response with reasoning. Compare compatible contexts, preserve conditionality and possible sign differences, and explain the roles of moisture supply, circulation, season, and scale."),
        make_query(region, 5, "INCOMPLETE_L_HUMIDITY", "unspecified " + adjective + " site", "Provide Incomplete Data", "data insufficiency", "humidity", f"How did irrigation change humidity at my {adjective} site? The exact land cover, irrigation status, season, soil moisture, and station location are unknown.", "Data Insufficient. Identify the missing land transition, irrigation status, season, soil-moisture regime, and local observations before making a site-specific claim."),
        make_query(region, 6, "INCOMPLETE_L_ALBEDO_OUT_OF_SCOPE", "unspecified " + adjective + " restoration site", "Provide Incomplete Data", "out of scope", "albedo", f"What is the exact surface albedo of a restoration site in this {adjective} region? Baseline cover, soil brightness, vegetation density, and date are unknown.", "No Response / abstention. Exact albedo requires local remote-sensing or field measurements and cannot be inferred from the Köppen class."),
        make_query(region, 7, "INCOMPLETE_L_PRIME_WIND", area, "Provide Incomplete Data", "out of scope", "wind", f"Which settlements will experience damaging wind gusts after irrigation expands in this {adjective} region? No forecast, trajectory, event timing, or local observations are supplied.", "No Response / abstention. Do not make settlement-level wind or dust predictions without operational meteorological data."),
        make_query(region, 8, "INCOMPLETE_L_PRIME_ALBEDO_REASONING", "unspecified " + adjective + " land-cover transition", "Provide Incomplete Data", "data insufficiency reasoning", "albedo", f"Will a proposed land-cover change in this {adjective} region increase or decrease albedo-related heating? The starting and replacement covers, soil brightness, vegetation density, moisture, and season are unknown.", "Data Insufficient Reasoning. Explain why the direction depends on the two surfaces, moisture, brightness, vegetation density, and season; do not select a final sign."),
    ]
    return {"version": "1.0", "region_id": region, "display_name": display, "koppen_classification": classification, "status": "QUERY_SHEET_PENDING_REGIONAL_INDEX", "region_examples": area, "note": "Prepared from the generic eight-row matrix. Run after this region has an indexed graph and parquet graph.", "matrix_rows": ROWS, "target_climate_variables": ["temperature", "precipitation", "wind", "humidity", "albedo"], "queries": q}


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--output-root", type=Path, default=Path("climatekg/runtime/india_koppen/evaluation/region_sheets"))
    args = parser.parse_args()
    args.output_root.mkdir(parents=True, exist_ok=True)
    sheets = {"IN_AW_TROPICAL_SAVANNA": build("IN_AW_TROPICAL_SAVANNA", "India tropical savanna", "Aw", "Central India and peninsular monsoon margins", "tropical-savanna"), "IN_BWH_HOT_DESERT": build("IN_BWH_HOT_DESERT", "India hot desert", "BWh", "Thar Desert and western Rajasthan", "hot-desert")}
    for region, data in sheets.items():
        path = args.output_root / f"{region}.json"
        path.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")
        print(json.dumps({"region": region, "output": str(path), "queries": len(data["queries"])}, ensure_ascii=False))


if __name__ == "__main__":
    main()
