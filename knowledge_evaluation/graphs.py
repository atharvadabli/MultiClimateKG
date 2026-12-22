"""Materialize whole-paper subsets from frozen regional Parquet graphs."""
from pathlib import Path
import argparse
import csv
import hashlib
from climatekg.parquet_graph import ParquetGraph
from climatekg.query import run_query

ROOT = Path(__file__).resolve().parent
LOCAL = ROOT / "local"
REGIONS = ROOT.parent / "climatekg/runtime/india_koppen/regions"
SURFACE = "surface_water_energy_and_vegetation"
ATMOSPHERE = "air_temperature_and_monsoon"
FULL = "all_papers"
RETAINED = "without_station_basin_and_monsoon_studies"
GROUPS = {
    "BSH": {SURFACE: [1,2,3,6,7,11,12], "shared_publications": [5,6,7,9,10]},
    "CWA": {SURFACE: [4,5,6,7,11,12], "shared_publications": [5,6,7,8,9]},
}


def groups(region):
    ids = set(range(1,13))
    result = {FULL: sorted(ids), **GROUPS[region]}
    result[ATMOSPHERE] = sorted(ids - set(result[SURFACE]))
    result["region_exclusive"] = sorted(ids - set(result["shared_publications"]))
    if region == "BSH":
        hidden = [3,7,9]
        result["withheld_station_basin_and_monsoon_studies"] = hidden
        result[RETAINED] = sorted(ids - set(hidden))
    return result


def papers(region):
    source, = REGIONS.glob(f"IN_{region}_*/graph/parquet_graph")
    values = ParquetGraph(source).read_corpus()
    result = {int(v.paper.id[1:]):v for v in values}
    if len(values) != 12 or sorted(result) != groups(region)[FULL]:
        raise ValueError("Regional corpus changed. Review assignments first.")
    with (ROOT.parent/"kg_review_bsh/regional_inventory.csv").open(encoding="utf-8-sig") as f:
        expected = {r["local_id"]:r["block_text_sha256"] for r in csv.DictReader(f)
                    if r["region"] == region}
    for paper in values:
        text = "".join(b.text for b in paper.source_blocks)
        if hashlib.sha256(text.encode()).hexdigest() != expected.get(paper.paper.id):
            raise ValueError(f"Source passages changed for {region} {paper.paper.id}")
    return result


def build():
    for region in GROUPS:
        corpus = papers(region)
        for name, members in groups(region).items():
            graph = ParquetGraph(LOCAL / region / name)
            subset = [corpus[n] for n in members]
            graph.write_corpus(subset)
            actual = graph.read_corpus()
            assert [v.paper.id for v in actual] == [p.paper.id for p in subset]
            graph.read_indexes()
            print(region, name, len(actual), sum(len(p.claims) for p in actual), flush=True)


def run(region, names):
    with (ROOT / region / "questions.csv").open(encoding="utf8") as f:
        rows = list(csv.DictReader(f))
    for row in rows:
        for name in names:
            graph = ParquetGraph(LOCAL / region / name)
            dest = LOCAL / "runs" / region / name
            qid = row["id"]
            if (dest / qid / "query_report.json").exists():
                continue
            print(region, name, qid, flush=True)
            run_query(row["question"], qid, graph.read_corpus(), dest,
                      indexes=graph.read_indexes())


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("action", choices=["build","run"])
    parser.add_argument("--region", choices=list(GROUPS), default="BSH")
    parser.add_argument("--graphs", nargs="+", default=[SURFACE, ATMOSPHERE, FULL])
    args = parser.parse_args()
    if args.action == "build":
        build()
    else:
        run(args.region, args.graphs)
