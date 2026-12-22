"""Curated evidence anchors. Each tuple is one requirement with alternatives."""
from itertools import combinations
from .graphs import RETAINED, groups


def references(region):
    wind = "0904" if region == "BSH" else "0805"
    rain = "1003" if region == "BSH" else "0903"
    references = {
        "basin_skin_temperature": [("0703",)],
        "low_level_wind": [(wind,)],
        "withdrawal_rain": [(rain,)],
        "evaporation": [("0701", "0902" if region == "BSH" else "0802")],
        "temperature": [("0703","0509","0806","0903","1011","0310") if region == "BSH" else ("0703","0803","0509","0202","0309","0310","0914")],
        "seasonality": [("0706","0902") if region == "BSH" else ("0703","0802")],
        "turbines": [], "snow": [], "precision": [],
    }
    if region == "BSH":
        references.update({
            "winter_stations": [("0310",)],
            "rabi_vapour": [("0604",)],
            "regional_contrast": [("0801",)],
            "two_temperatures": [("0703",), ("0801",)],
            "water_and_wind": [("0705",), (wind,)],
            "winter_and_rain": [("0310",), (rain,)],
        })
    else:
        references.update({
            "wetland_heat": [("1102",)],
            "rainfed_boundary": [("0401",)],
            "interlinking": [("1001",)],
            "temperature_and_wind": [("0703",), (wind,)],
            "wetland_and_monsoon": [("1102",), (rain,)],
            "soil_and_rain": [("0401",), ("1001",)],
        })
    return {key: [[f"P{int(x[:2]):06d}_CL{int(x[2:]):03d}" for x in alt]
                  for alt in requirements] for key,requirements in references.items()}


def coverage(requirements, claim_ids):
    if not requirements:
        return "negative control"
    hits = sum(bool(set(alt) & claim_ids) for alt in requirements)
    return "full" if hits == len(requirements) else "partial" if hits else "none"


def baseline(region, corpus):
    refs = references(region)
    ids = {i:{c.id for c in p.claims} for i,p in corpus.items()}
    def counts(members):
        selected = set().union(*(ids[i] for i in members))
        return sum(coverage(r,selected) == "full" for r in refs.values())
    plan = groups(region)
    rows = []
    for subset in combinations(corpus, len(plan["surface_water_energy_and_vegetation"])):
        rows.append(["partition", sorted(subset), counts(subset), counts(set(corpus)-set(subset))])
    if region == "BSH":
        for n in range(4):
            for add in combinations([3,7,9],n):
                rows.append(["restore",list(add),counts(plan[RETAINED]+list(add)), ""])
    return rows
