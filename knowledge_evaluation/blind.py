"""Build blinded local inputs. No files are sent to a service."""
import json
from pathlib import Path
import pyarrow.parquet as pq
from .graphs import LOCAL, ROOT, RETAINED, REGIONS

TYPES = dict(Paper="papers", SourceBlock="source_blocks", Context="contexts",
             Facet="facets", Claim="claims", Transition="transitions", State="states")


def read(path):
    source = pq.ParquetFile(path)
    names = [k for k in source.schema_arrow.names if "embedding" not in k
             and k not in {"source_file","metadata_json","_row_order"}]
    return source.read(columns=names).to_pylist()


def prepare():
    root = LOCAL / "BSH" / RETAINED
    dest = LOCAL / "blind_review"
    dest.mkdir(parents=True,exist_ok=True)
    schema = ROOT.parent / "kg_review_bsh/kg_schema.md"
    (dest/"schema.md").write_bytes(schema.read_bytes())
    edges = read(root/"relationships.parquet")
    tables = {k:read(root/(v+".parquet")) for k,v in TYPES.items()}
    for paper in tables["Paper"]:
        key = paper["id"]
        records = {typ:[r for r in rows if (r["id"] if typ=="Paper" else r["owner_paper_id"])==key]
                   for typ,rows in tables.items()}
        links = [e for e in edges if e["paper_id"]==key]
        ids = {r["id"] for rows in records.values() for r in rows}
        assert all(e["source_id"] in ids and e["target_id"] in ids for e in links)
        (dest/(key+".json")).write_text(json.dumps(dict(nodes=records,edges=links)),encoding="utf8")
    # Present all candidates in a separate round without membership labels.
    source, = REGIONS.glob("IN_BSH*/graph/parquet_graph")
    other, = REGIONS.glob("IN_CWA*/graph/parquet_graph")
    pool = read(source/"papers.parquet") + read(other/"papers.parquet")
    candidates = []
    for i, (region,index) in enumerate([("CWA",2),("BSH",7),("CWA",10),("BSH",3),
                                       ("CWA",1),("CWA",3),("BSH",9),("CWA",12)],1):
        paper = next(p for p in (pool[:12] if region=="BSH" else pool[12:]) if p["id"]==f"P{index:06d}")
        folder = source if region=="BSH" else other
        blocks = [b["text"] for b in read(folder/"source_blocks.parquet") if b["paper_id"]==paper["id"]]
        candidates.append(dict(candidate=f"C{i}", title=paper["title"],doi=paper["doi"],
                               opening_text=" ".join(blocks)[:4500]))
    (LOCAL/"round_two_candidates.json").write_text(json.dumps(candidates),encoding="utf8")


if __name__=="__main__":
    prepare()
