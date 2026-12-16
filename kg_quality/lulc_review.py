"""Repeat a small, source-anchored LULC audit against the current Parquet graphs.

This script verifies identity and counts reviewed decisions. A new/changed record
needs review. No language model, fuzzy text matching or graph writes.
"""
import hashlib
import json
import re
from pathlib import Path
from collections import defaultdict
import pyarrow.parquet as pq

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent / "climatekg/runtime/india_koppen/graphs"


def fingerprint(obj):
    return hashlib.sha256(json.dumps(obj, sort_keys=True).encode()).hexdigest()


def load_graph(folder):
    tables = {}
    for name in ["claims", "facets", "contexts", "transitions", "source_blocks"]:
        f = folder / "parquet_graph" / (name + ".parquet")
        cols = [c for c in pq.read_schema(f).names if "embedding" not in c and c != "_row_order"]
        data = pq.read_table(f, columns=cols).to_pylist()
        tables[name] = {x["id"]: x for x in data}
        if len(data) != len(tables[name]):
            raise ValueError(f"Repeated {name} IDs in {folder}")
    return tables


def snapshot(t, row):
    # Hash every Claim in this paper, including for absence judgments.
    pid = row["paper"]
    paper = {key: {k:v for k,v in t[key].items() if v["owner_paper_id"] == pid}
             for key in ("claims", "contexts", "facets", "transitions")}
    refs = set(row["reference_blocks"])
    for claim in paper["claims"].values():
        refs.update(claim["evidence_block_ids"] or [])
    paper["passages"] = {b:t["source_blocks"][b]["text"] for b in sorted(refs)}
    return fingerprint(paper)


def examine(t, row):
    status = row["decision"]
    if snapshot(t, row) != row["fingerprint"]:
        status = "review_again"
    details = []
    for cid in row["claims"]:
        c = t["claims"].get(cid)
        if not c or c["paper_id"] != row["paper"]:
            status = "review_again"
            continue
        scope = t["transitions" if c["scope_type"] == "transition" else "contexts"][c["scope_id"]]
        details.append(dict(id=cid, source=json.loads(c["from_json"]), target=json.loads(c["to_json"]),
                            description=c["description"], relation=c["relation"], scope=scope,
                            conditioning=c["conditioning_facet_ids"], blocks=c["evidence_block_ids"]))
    return dict(**row, current=status, records=details,
                reference_text={b:t["source_blocks"][b]["text"] for b in row["reference_blocks"]})


def run():
    rows = json.loads((HERE/"lulc_cases.json").read_bytes())
    groups = defaultdict(list)
    for row in rows:
        groups[row["region"]].append(row)
    report = {"design":"Targeted AI review of named findings, no population estimates", "regions":{}}
    for folder in sorted(ROOT.glob("IN_*")):
        if folder.name not in groups:
            report["regions"][folder.name] = "no reviewed controls"
            continue
        graph = load_graph(folder)
        report["regions"][folder.name] = [examine(graph,r) for r in groups[folder.name]]
    missing = set(groups)-set(report["regions"])
    if missing:
        raise ValueError(f"Missing graphs {missing}")
    # Counts have a different meaning for each dimension. Keep each unit separate.
    counts = defaultdict(lambda:defaultdict(int))
    for records in report["regions"].values():
        if isinstance(records,list):
            for r in records:
                counts[r["test"]][r["current"]] += 1
    report["counts"] = counts
    # Repeated citations may communicate a caveat. Inspect the statements before
    # judging whether the same result is being given extra weight.
    query = HERE.parent/"bsh_runs/bsh-20261019T-matrix/q/BQ01/query_report.json"
    if query.exists():
        answer = json.loads(query.read_bytes())["answer"]
        report["BQ01_CL011_mentions"] = [s for s in answer.splitlines()
                                         if re.search(r"\bP000003_CL011\b",s)]
    out = HERE/"results"
    out.mkdir(exist_ok=True)
    (out/"lulc_review.json").write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf8")
    print(json.dumps(counts, indent=2))


if __name__ == "__main__":
    run()

